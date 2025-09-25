from flask import request, jsonify
from app import app, db, token_required, admin_required, send_email
from app import User, Volunteer, NGO, Project, Task, TaskAssignment, ContactMessage
from datetime import datetime
import json

# Volunteer Dashboard Routes
@app.route('/api/volunteer/dashboard', methods=['GET'])
@token_required
def volunteer_dashboard(current_user):
    try:
        if current_user.user_type != 'volunteer':
            return jsonify({'message': 'Volunteer access required'}), 403
        
        volunteer = current_user.volunteer_profile
        if not volunteer:
            return jsonify({'message': 'Volunteer profile not found'}), 404
        
        # Get task assignments
        assignments = TaskAssignment.query.filter_by(volunteer_id=volunteer.id).all()
        
        pending_tasks = []
        completed_tasks = []
        
        for assignment in assignments:
            task_data = {
                'id': assignment.task.id,
                'title': assignment.task.title,
                'description': assignment.task.description,
                'project_title': assignment.task.project.title,
                'ngo_name': assignment.task.project.ngo.organization_name,
                'deadline': assignment.task.deadline.isoformat() if assignment.task.deadline else None,
                'estimated_hours': assignment.task.estimated_hours,
                'status': assignment.status,
                'assigned_at': assignment.assigned_at.isoformat(),
                'hours_logged': assignment.hours_logged
            }
            
            if assignment.status in ['assigned', 'in_progress']:
                pending_tasks.append(task_data)
            elif assignment.status == 'completed':
                completed_tasks.append(task_data)
        
        dashboard_data = {
            'volunteer_info': {
                'name': volunteer.full_name,
                'total_hours': volunteer.total_hours,
                'points': volunteer.points,
                'badge_level': volunteer.badge_level
            },
            'stats': {
                'pending_tasks': len(pending_tasks),
                'completed_tasks': len(completed_tasks),
                'total_hours': volunteer.total_hours,
                'points': volunteer.points
            },
            'pending_tasks': pending_tasks[:5],  # Latest 5
            'completed_tasks': completed_tasks[:5]  # Latest 5
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get dashboard: {str(e)}'}), 500

@app.route('/api/volunteer/tasks/<int:task_id>/start', methods=['POST'])
@token_required
def start_task(current_user, task_id):
    try:
        if current_user.user_type != 'volunteer':
            return jsonify({'message': 'Volunteer access required'}), 403
        
        volunteer = current_user.volunteer_profile
        assignment = TaskAssignment.query.filter_by(
            task_id=task_id, 
            volunteer_id=volunteer.id
        ).first()
        
        if not assignment:
            return jsonify({'message': 'Task assignment not found'}), 404
        
        if assignment.status != 'assigned':
            return jsonify({'message': 'Task cannot be started'}), 400
        
        assignment.status = 'in_progress'
        assignment.started_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({'message': 'Task started successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to start task: {str(e)}'}), 500

@app.route('/api/volunteer/tasks/<int:task_id>/complete', methods=['POST'])
@token_required
def complete_task(current_user, task_id):
    try:
        if current_user.user_type != 'volunteer':
            return jsonify({'message': 'Volunteer access required'}), 403
        
        data = request.get_json()
        hours_logged = data.get('hours_logged', 0)
        feedback = data.get('feedback', '')
        
        volunteer = current_user.volunteer_profile
        assignment = TaskAssignment.query.filter_by(
            task_id=task_id, 
            volunteer_id=volunteer.id
        ).first()
        
        if not assignment:
            return jsonify({'message': 'Task assignment not found'}), 404
        
        if assignment.status != 'in_progress':
            return jsonify({'message': 'Task is not in progress'}), 400
        
        # Update assignment
        assignment.status = 'completed'
        assignment.completed_at = datetime.utcnow()
        assignment.hours_logged = hours_logged
        assignment.feedback = feedback
        
        # Update volunteer stats
        volunteer.total_hours += hours_logged
        volunteer.points += hours_logged * 3  # 3 points per hour
        
        # Update badge level based on hours
        if volunteer.total_hours >= 500:
            volunteer.badge_level = 'gold'
        elif volunteer.total_hours >= 200:
            volunteer.badge_level = 'silver'
        else:
            volunteer.badge_level = 'bronze'
        
        # Update task status
        task = assignment.task
        task.status = 'completed'
        
        db.session.commit()
        
        # Send completion email
        email_template = """
        <h2>Task Completed Successfully!</h2>
        <p>Dear {volunteer_name},</p>
        <p>Congratulations! You have successfully completed the task: <strong>{task_title}</strong></p>
        <p>Hours logged: {hours_logged}</p>
        <p>Points earned: {points_earned}</p>
        <p>Total points: {total_points}</p>
        <p>Badge level: {badge_level}</p>
        <p>Thank you for your valuable contribution!</p>
        <p>Best regards,<br>The SevaSetu Team</p>
        """
        
        send_email(
            current_user.email,
            'Task Completed - SevaSetu',
            email_template,
            volunteer_name=volunteer.full_name,
            task_title=task.title,
            hours_logged=hours_logged,
            points_earned=hours_logged * 3,
            total_points=volunteer.points,
            badge_level=volunteer.badge_level.title()
        )
        
        return jsonify({
            'message': 'Task completed successfully',
            'points_earned': hours_logged * 3,
            'total_points': volunteer.points,
            'badge_level': volunteer.badge_level
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to complete task: {str(e)}'}), 500

# NGO Routes
@app.route('/api/ngo/dashboard', methods=['GET'])
@token_required
def ngo_dashboard(current_user):
    try:
        if current_user.user_type != 'ngo':
            return jsonify({'message': 'NGO access required'}), 403
        
        ngo = current_user.ngo_profile
        if not ngo:
            return jsonify({'message': 'NGO profile not found'}), 404
        
        # Get projects
        projects = Project.query.filter_by(ngo_id=ngo.id).all()
        
        active_projects = [p for p in projects if p.status == 'active']
        completed_projects = [p for p in projects if p.status == 'completed']
        pending_approval = [p for p in projects if not p.is_approved]
        
        # Get total volunteers
        total_volunteers = 0
        for project in projects:
            total_volunteers += project.volunteers_registered
        
        dashboard_data = {
            'ngo_info': {
                'name': ngo.organization_name,
                'is_approved': ngo.is_approved
            },
            'stats': {
                'total_projects': len(projects),
                'active_projects': len(active_projects),
                'completed_projects': len(completed_projects),
                'total_volunteers': total_volunteers,
                'pending_approval': len(pending_approval)
            },
            'recent_projects': [
                {
                    'id': p.id,
                    'title': p.title,
                    'status': p.status,
                    'volunteers_registered': p.volunteers_registered,
                    'volunteers_needed': p.volunteers_needed,
                    'created_at': p.created_at.isoformat(),
                    'is_approved': p.is_approved
                } for p in projects[:5]
            ]
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get dashboard: {str(e)}'}), 500

@app.route('/api/ngo/projects', methods=['POST'])
@token_required
def create_project(current_user):
    try:
        if current_user.user_type != 'ngo':
            return jsonify({'message': 'NGO access required'}), 403
        
        ngo = current_user.ngo_profile
        if not ngo or not ngo.is_approved:
            return jsonify({'message': 'NGO must be approved to create projects'}), 403
        
        data = request.get_json()
        
        required_fields = ['title', 'description', 'category']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        # Parse dates
        start_date = None
        end_date = None
        
        if data.get('start_date'):
            start_date = datetime.fromisoformat(data['start_date'].replace('Z', '+00:00'))
        
        if data.get('end_date'):
            end_date = datetime.fromisoformat(data['end_date'].replace('Z', '+00:00'))
        
        project = Project(
            ngo_id=ngo.id,
            title=data['title'],
            description=data['description'],
            category=data['category'],
            location=data.get('location', ''),
            start_date=start_date,
            end_date=end_date,
            volunteers_needed=data.get('volunteers_needed', 1),
            requirements=data.get('requirements', ''),
            status='draft'
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify({
            'message': 'Project created successfully',
            'project_id': project.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to create project: {str(e)}'}), 500

@app.route('/api/ngo/projects/<int:project_id>/tasks', methods=['POST'])
@token_required
def create_task(current_user, project_id):
    try:
        if current_user.user_type != 'ngo':
            return jsonify({'message': 'NGO access required'}), 403
        
        ngo = current_user.ngo_profile
        project = Project.query.filter_by(id=project_id, ngo_id=ngo.id).first()
        
        if not project:
            return jsonify({'message': 'Project not found'}), 404
        
        data = request.get_json()
        
        required_fields = ['title', 'description']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'message': f'{field} is required'}), 400
        
        deadline = None
        if data.get('deadline'):
            deadline = datetime.fromisoformat(data['deadline'].replace('Z', '+00:00'))
        
        task = Task(
            project_id=project.id,
            title=data['title'],
            description=data['description'],
            estimated_hours=data.get('estimated_hours', 1),
            deadline=deadline,
            priority=data.get('priority', 'medium')
        )
        
        db.session.add(task)
        db.session.commit()
        
        return jsonify({
            'message': 'Task created successfully',
            'task_id': task.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to create task: {str(e)}'}), 500

# Admin Routes
@app.route('/api/admin/dashboard', methods=['GET'])
@token_required
@admin_required
def admin_dashboard(current_user):
    try:
        # Get statistics
        total_users = User.query.count()
        total_volunteers = Volunteer.query.count()
        total_ngos = NGO.query.count()
        total_projects = Project.query.count()
        
        pending_ngo_approvals = NGO.query.filter_by(is_approved=False).count()
        pending_project_approvals = Project.query.filter_by(is_approved=False).count()
        
        # Get recent registrations
        recent_volunteers = db.session.query(User, Volunteer).join(
            Volunteer, User.id == Volunteer.user_id
        ).order_by(User.created_at.desc()).limit(5).all()
        
        recent_ngos = db.session.query(User, NGO).join(
            NGO, User.id == NGO.user_id
        ).order_by(User.created_at.desc()).limit(5).all()
        
        dashboard_data = {
            'stats': {
                'total_users': total_users,
                'total_volunteers': total_volunteers,
                'total_ngos': total_ngos,
                'total_projects': total_projects,
                'pending_ngo_approvals': pending_ngo_approvals,
                'pending_project_approvals': pending_project_approvals
            },
            'recent_volunteers': [
                {
                    'id': vol.id,
                    'name': vol.full_name,
                    'email': user.email,
                    'joined_date': user.created_at.isoformat()
                } for user, vol in recent_volunteers
            ],
            'recent_ngos': [
                {
                    'id': ngo.id,
                    'name': ngo.organization_name,
                    'email': user.email,
                    'joined_date': user.created_at.isoformat(),
                    'is_approved': ngo.is_approved
                } for user, ngo in recent_ngos
            ]
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get admin dashboard: {str(e)}'}), 500

@app.route('/api/admin/ngos/pending', methods=['GET'])
@token_required
@admin_required
def get_pending_ngos(current_user):
    try:
        pending_ngos = db.session.query(User, NGO).join(
            NGO, User.id == NGO.user_id
        ).filter(NGO.is_approved == False).all()
        
        ngo_list = []
        for user, ngo in pending_ngos:
            ngo_data = {
                'id': ngo.id,
                'organization_name': ngo.organization_name,
                'contact_person': ngo.contact_person,
                'email': user.email,
                'phone': ngo.phone,
                'description': ngo.description,
                'focus_areas': ngo.focus_areas,
                'registration_number': ngo.registration_number,
                'website': ngo.website,
                'created_at': user.created_at.isoformat()
            }
            ngo_list.append(ngo_data)
        
        return jsonify({'pending_ngos': ngo_list}), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get pending NGOs: {str(e)}'}), 500

@app.route('/api/admin/ngos/<int:ngo_id>/approve', methods=['POST'])
@token_required
@admin_required
def approve_ngo(current_user, ngo_id):
    try:
        ngo = NGO.query.get(ngo_id)
        if not ngo:
            return jsonify({'message': 'NGO not found'}), 404
        
        ngo.is_approved = True
        ngo.approval_date = datetime.utcnow()
        
        db.session.commit()
        
        # Send approval email
        email_template = """
        <h2>NGO Approval - SevaSetu</h2>
        <p>Dear {organization_name},</p>
        <p>Congratulations! Your NGO registration has been approved by our admin team.</p>
        <p>You can now:</p>
        <ul>
            <li>Create and manage projects</li>
            <li>Post volunteer opportunities</li>
            <li>Connect with volunteers in your area</li>
        </ul>
        <p>Thank you for joining SevaSetu and making a difference in the community!</p>
        <p>Best regards,<br>The SevaSetu Team</p>
        """
        
        send_email(
            ngo.user.email,
            'NGO Approved - SevaSetu',
            email_template,
            organization_name=ngo.organization_name
        )
        
        return jsonify({'message': 'NGO approved successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to approve NGO: {str(e)}'}), 500

@app.route('/api/admin/ngos/<int:ngo_id>/reject', methods=['POST'])
@token_required
@admin_required
def reject_ngo(current_user, ngo_id):
    try:
        data = request.get_json()
        reason = data.get('reason', 'No reason provided')
        
        ngo = NGO.query.get(ngo_id)
        if not ngo:
            return jsonify({'message': 'NGO not found'}), 404
        
        # Send rejection email
        email_template = """
        <h2>NGO Registration Status - SevaSetu</h2>
        <p>Dear {organization_name},</p>
        <p>Thank you for your interest in joining SevaSetu. After careful review, we are unable to approve your NGO registration at this time.</p>
        <p>Reason: {reason}</p>
        <p>If you believe this is an error or would like to reapply, please contact our support team.</p>
        <p>Best regards,<br>The SevaSetu Team</p>
        """
        
        send_email(
            ngo.user.email,
            'NGO Registration Status - SevaSetu',
            email_template,
            organization_name=ngo.organization_name,
            reason=reason
        )
        
        # Delete the NGO and user account
        user = ngo.user
        db.session.delete(ngo)
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': 'NGO rejected and removed'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to reject NGO: {str(e)}'}), 500

# Leaderboard Route
@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    try:
        top_volunteers = Volunteer.query.order_by(
            Volunteer.points.desc()
        ).limit(10).all()
        
        leaderboard = []
        for i, volunteer in enumerate(top_volunteers, 1):
            volunteer_data = {
                'rank': i,
                'name': volunteer.full_name,
                'points': volunteer.points,
                'total_hours': volunteer.total_hours,
                'badge_level': volunteer.badge_level
            }
            leaderboard.append(volunteer_data)
        
        return jsonify({'leaderboard': leaderboard}), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get leaderboard: {str(e)}'}), 500

# Statistics Route
@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        stats = {
            'total_volunteers': Volunteer.query.count(),
            'total_ngos': NGO.query.filter_by(is_approved=True).count(),
            'total_projects': Project.query.filter_by(is_approved=True).count(),
            'completed_tasks': TaskAssignment.query.filter_by(status='completed').count(),
            'total_hours': db.session.query(db.func.sum(Volunteer.total_hours)).scalar() or 0
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({'message': f'Failed to get stats: {str(e)}'}), 500