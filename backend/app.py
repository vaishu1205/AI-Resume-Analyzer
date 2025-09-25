"""
AI Resume Analyzer & Career Coach - Main Flask Application
RESTful API for resume analysis and career suggestions
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
import os
from datetime import datetime, timedelta
import sys
from flask_mail import Mail, Message

# Add current directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Import modules
from backend.model.resume_parser import resume_parser
from backend.model.jd_parser import jd_parser
from backend.model.similarity import similarity_calculator
from backend.model.career_suggestions import career_suggestions_engine
from backend.utils.file_upload import file_upload_handler
from backend.utils.text_clean import text_cleaner

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['JWT_SECRET_KEY'] = 'jwt-secret-key-change-this-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=1)
import os
DB_PATH = os.path.join(os.path.dirname(__file__), 'resume_analyzer.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
print(f"Database location: {DB_PATH}")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
# Email Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'jsaivaishnavi15@gmail.com'  # CHANGE THIS
app.config['MAIL_PASSWORD'] = 'hxllldwirnpzaepb'     # CHANGE THIS
app.config['MAIL_DEFAULT_SENDER'] = 'your-email@gmail.com'

mail = Mail(app)
# Initialize extensions
CORS(app)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has expired'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'error': 'Invalid token'}), 422

# Database Models
class User(db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_verified = db.Column(db.Boolean, default=False)
    verification_code = db.Column(db.String(6))
    
    def __repr__(self):
        return f'<User {self.email}>'

class Analysis(db.Model):
    """Analysis history model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    resume_filename = db.Column(db.String(200))
    jd_filename = db.Column(db.String(200))
    match_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Analysis {self.id}>'

# Create tables
# with app.app_context():
    
#     db.create_all()
# Force database initialization
def init_database():
    with app.app_context():
        try:
            # Check if tables exist
            db.engine.connect()
            db.create_all()
            print("✅ Database tables created/verified")
        except Exception as e:
            print(f"❌ Database error: {e}")

# Initialize database before running
init_database()



# ============================================
# AUTHENTICATION ROUTES
# ============================================

# @app.route('/api/auth/register', methods=['POST'])
# def register():
    # """Register a new user"""
    # try:
    #     data = request.get_json()
        
    #     email = data.get('email')
    #     password = data.get('password')
    #     full_name = data.get('full_name', '')
        
    #     # Validation
    #     if not email or not password:
    #         return jsonify({'error': 'Email and password required'}), 400
        
    #     # Check if user exists
    #     if User.query.filter_by(email=email).first():
    #         return jsonify({'error': 'Email already registered'}), 400
        
    #     # Hash password
    #     hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
    #     # Create user
    #     user = User(email=email, password=hashed_password, full_name=full_name)
    #     db.session.add(user)
    #     db.session.commit()
        
    #     print(f"✅ User registered: {email}")  # Debug line
        
    #     return jsonify({
    #         'message': 'User registered successfully',
    #         'user_id': user.id
    #     }), 201
    
    # except Exception as e:
    #     print(f"❌ Registration error: {e}")  # Debug line
    #     db.session.rollback()
    #     return jsonify({'error': str(e)}), 500


@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user with email verification"""
    try:
        data = request.get_json()
        
        email = data.get('email')
        password = data.get('password')
        full_name = data.get('full_name', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Generate 6-digit verification code
        import random
        verification_code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        
        # Hash password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create user (not verified)
        user = User(
            email=email, 
            password=hashed_password, 
            full_name=full_name,
            is_verified=False,
            verification_code=verification_code
        )
        db.session.add(user)
        db.session.commit()
        
        # Send verification email
        try:
            msg = Message(
                subject='Verify Your Email - AI Resume Analyzer',
                recipients=[email],
                html=f"""
                <div style="font-family: Arial; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #6366f1;">Welcome to AI Resume Analyzer!</h2>
                    <p>Your verification code is:</p>
                    <div style="background: #f3f4f6; padding: 20px; text-align: center; font-size: 32px; font-weight: bold; letter-spacing: 5px;">
                        {verification_code}
                    </div>
                    <p>This code expires in 10 minutes.</p>
                    <p>If you didn't create an account, please ignore this email.</p>
                </div>
                """
            )
            mail.send(msg)
            
            print(f"✅ Verification email sent to: {email}")
            
            return jsonify({
                'message': 'Registration successful! Check your email for verification code.',
                'user_id': user.id,
                'requires_verification': True
            }), 201
            
        except Exception as e:
            print(f"❌ Email sending failed: {e}")
            return jsonify({
                'message': 'Account created but email failed. Use code: ' + verification_code,
                'requires_verification': True,
                'debug_code': verification_code  # Remove in production
            }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500



@app.route('/api/auth/verify', methods=['POST'])
def verify_email():
    """Verify email with code"""
    try:
        data = request.get_json()
        email = data.get('email')
        code = data.get('code')
        
        if not email or not code:
            return jsonify({'error': 'Email and code required'}), 400
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if user.is_verified:
            return jsonify({'message': 'Already verified'}), 200
        
        if user.verification_code == code:
            user.is_verified = True
            user.verification_code = None
            db.session.commit()
            
            # Auto-login after verification
            # access_token = create_access_token(identity=user.id)
            access_token = create_access_token(identity=str(user.id))
            
            print(f"✅ Email verified: {email}")
            
            return jsonify({
                'message': 'Email verified successfully!',
                'access_token': access_token,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'full_name': user.full_name
                }
            }), 200
        else:
            return jsonify({'error': 'Invalid verification code'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    


@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        
        email = data.get('email')
        password = data.get('password')
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user or not bcrypt.check_password_hash(user.password, password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Create access token
        # access_token = create_access_token(identity=user.id)
        access_token = create_access_token(identity=str(user.id))
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name
            }
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'created_at': user.created_at.strftime('%Y-%m-%d')
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    


# Enhanced History Endpoints
@app.route('/api/history/detailed/<int:analysis_id>', methods=['GET'])
@jwt_required()
def get_analysis_details(analysis_id):
    """Get detailed analysis results"""
    try:
        user_id = get_jwt_identity()
        
        analysis = Analysis.query.filter_by(id=analysis_id, user_id=user_id).first()
        
        if not analysis:
            return jsonify({'error': 'Analysis not found'}), 404
        
        return jsonify({
            'id': analysis.id,
            'resume_filename': analysis.resume_filename,
            'jd_filename': analysis.jd_filename,
            'match_score': analysis.match_score,
            'created_at': analysis.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'message': 'Analysis details loaded successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/delete/<int:analysis_id>', methods=['DELETE'])
@jwt_required()
def delete_analysis(analysis_id):
    """Delete a specific analysis"""
    try:
        user_id = get_jwt_identity()
        
        analysis = Analysis.query.filter_by(id=analysis_id, user_id=user_id).first()
        
        if not analysis:
            return jsonify({'error': 'Analysis not found'}), 404
        
        db.session.delete(analysis)
        db.session.commit()
        
        print(f"✅ Analysis deleted: ID {analysis_id}")
        
        return jsonify({'message': 'Analysis deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    """Get user statistics for profile page"""
    try:
        user_id = get_jwt_identity()
        
        analyses = Analysis.query.filter_by(user_id=user_id).all()
        
        if not analyses:
            return jsonify({
                'total_analyses': 0,
                'average_score': 0,
                'highest_score': 0,
                'latest_analysis': None
            }), 200
        
        scores = [a.match_score for a in analyses if a.match_score]
        
        stats = {
            'total_analyses': len(analyses),
            'average_score': round(sum(scores) / len(scores), 1) if scores else 0,
            'highest_score': max(scores) if scores else 0,
            'latest_analysis': {
                'date': analyses[-1].created_at.strftime('%Y-%m-%d'),
                'score': analyses[-1].match_score
            } if analyses else None
        }
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# RESUME ANALYSIS ROUTES
# ============================================

@app.route('/api/upload/resume', methods=['POST'])
def upload_resume():
    """Upload and parse resume"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'No resume file provided'}), 400
        
        resume_file = request.files['resume']
        
        # Save file
        success, message, filepath = file_upload_handler.save_file(resume_file, 'resume')
        
        if not success:
            return jsonify({'error': message}), 400
        
        # Parse resume
        parsed_data = resume_parser.parse_resume(filepath)
        
        if 'error' in parsed_data:
            return jsonify({'error': parsed_data['error']}), 500
        
        return jsonify({
            'message': 'Resume uploaded and parsed successfully',
            'filepath': filepath,
            'data': parsed_data
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/auth/update-profile', methods=['POST'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        full_name = data.get('full_name', '').strip()
        
        if full_name:
            user.full_name = full_name
            db.session.commit()
            print(f"✅ Profile updated: {user.email}")
            
            return jsonify({
                'message': 'Profile updated successfully',
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'full_name': user.full_name
                }
            }), 200
        else:
            return jsonify({'error': 'Name cannot be empty'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Current and new passwords required'}), 400
        
        # Verify current password
        if not bcrypt.check_password_hash(user.password, current_password):
            return jsonify({'error': 'Current password is incorrect'}), 400
        
        # Update password
        hashed_password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        user.password = hashed_password
        db.session.commit()
        
        print(f"✅ Password changed: {user.email}")
        
        return jsonify({'message': 'Password changed successfully'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/download-data', methods=['GET'])
@jwt_required()
def download_data():
    """Download user data"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get user's analyses
        analyses = Analysis.query.filter_by(user_id=user_id).all()
        
        user_data = {
            'profile': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
                'created_at': user.created_at.isoformat(),
                'is_verified': user.is_verified
            },
            'analyses': [
                {
                    'id': analysis.id,
                    'resume_filename': analysis.resume_filename,
                    'jd_filename': analysis.jd_filename,
                    'match_score': analysis.match_score,
                    'created_at': analysis.created_at.isoformat()
                }
                for analysis in analyses
            ],
            'export_date': datetime.utcnow().isoformat()
        }
        
        print(f"✅ Data exported: {user.email}")
        
        return jsonify(user_data), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/delete-account', methods=['DELETE'])
@jwt_required()
def delete_account():
    """Delete user account and all data"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Delete user's analyses first
        Analysis.query.filter_by(user_id=user_id).delete()
        
        # Delete user
        db.session.delete(user)
        db.session.commit()
        
        print(f"✅ Account deleted: {user.email}")
        
        return jsonify({'message': 'Account deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload/jd', methods=['POST'])
def upload_jd():
    """Upload and parse job description"""
    try:
        # Check if file or text provided
        if 'jd' in request.files:
            jd_file = request.files['jd']
            
            # Save file
            success, message, filepath = file_upload_handler.save_file(jd_file, 'jd')
            
            if not success:
                return jsonify({'error': message}), 400
            
            # Parse JD
            parsed_data = jd_parser.parse_jd(filepath)
        
        elif request.is_json:
            # Text JD provided
            data = request.get_json()
            jd_text = data.get('jd_text', '')
            
            if not jd_text:
                return jsonify({'error': 'No job description provided'}), 400
            
            parsed_data = jd_parser.parse_jd(jd_text)
        
        else:
            return jsonify({'error': 'No job description provided'}), 400
        
        if 'error' in parsed_data:
            return jsonify({'error': parsed_data['error']}), 500
        
        return jsonify({
            'message': 'Job description parsed successfully',
            'data': parsed_data
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# @app.route('/api/analyze', methods=['POST'])
# def analyze():
    """Analyze resume against job description"""
    try:
        data = request.get_json()
        
        resume_data = data.get('resume_data')
        jd_data = data.get('jd_data')
        
        if not resume_data or not jd_data:
            return jsonify({'error': 'Resume and job description data required'}), 400
        
        # Calculate match score
        match_results = similarity_calculator.calculate_overall_match(resume_data, jd_data)
        
        # Generate career suggestions
        suggestions = career_suggestions_engine.generate_comprehensive_suggestions(
            resume_data, jd_data, match_results
        )
        
        # Combine results
        analysis_results = {
            'match_results': match_results,
            'suggestions': suggestions,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Save to database if user is authenticated
        try:
            user_id = get_jwt_identity() if request.headers.get('Authorization') else None
            
            if user_id:
                analysis = Analysis(
                    user_id=user_id,
                    resume_filename=resume_data.get('filename', 'Unknown'),
                    jd_filename=jd_data.get('job_title', 'Unknown'),
                    match_score=match_results['final_percentage']
                )
                db.session.add(analysis)
                db.session.commit()
        except:
            pass  # Continue even if saving to DB fails
        
        return jsonify({
            'message': 'Analysis completed successfully',
            'results': analysis_results
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Analyze resume against job description"""
    try:
        data = request.get_json()
        
        resume_data = data.get('resume_data')
        jd_data = data.get('jd_data')
        
        if not resume_data or not jd_data:
            return jsonify({'error': 'Resume and job description data required'}), 400
        
        # Calculate match score
        match_results = similarity_calculator.calculate_overall_match(resume_data, jd_data)
        
        # Generate career suggestions
        suggestions = career_suggestions_engine.generate_comprehensive_suggestions(
            resume_data, jd_data, match_results
        )
        
        # Combine results
        analysis_results = {
            'match_results': match_results,
            'suggestions': suggestions,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # IMPORTANT: Save to database if user is authenticated
        try:
            # Check if user is logged in
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
                # Decode token to get user_id (simplified - you may need to use jwt library)
                from flask_jwt_extended import decode_token
                decoded = decode_token(token)
                user_id = decoded['sub']
                
                # Save analysis to database
                analysis = Analysis(
                    user_id=user_id,
                    resume_filename=resume_data.get('summary', 'Resume')[:50],  # First 50 chars
                    jd_filename=jd_data.get('job_title', 'Job Description')[:50],
                    match_score=match_results['final_percentage']
                )
                db.session.add(analysis)
                db.session.commit()
                print(f"✅ Analysis saved for user {user_id}")
        except Exception as e:
            print(f"⚠️ Could not save analysis: {e}")
            # Continue without saving - analysis still works
        
        return jsonify({
            'message': 'Analysis completed successfully',
            'results': analysis_results
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/test-auth', methods=['GET'])
@jwt_required()
def test_auth():
    """Test JWT authentication"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        return jsonify({
            'message': 'JWT working',
            'user_id': user_id,
            'user_email': user.email if user else 'User not found'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/full', methods=['POST'])
def analyze_full():
    """Complete analysis - upload files and analyze in one request"""
    try:
        if 'resume' not in request.files or 'jd' not in request.files:
            return jsonify({'error': 'Both resume and job description required'}), 400
        
        resume_file = request.files['resume']
        jd_file = request.files['jd']
        
        # Save and parse resume
        success, message, resume_path = file_upload_handler.save_file(resume_file, 'resume')
        if not success:
            return jsonify({'error': f'Resume error: {message}'}), 400
        
        resume_data = resume_parser.parse_resume(resume_path)
        
        # Save and parse JD
        success, message, jd_path = file_upload_handler.save_file(jd_file, 'jd')
        if not success:
            return jsonify({'error': f'JD error: {message}'}), 400
        
        jd_data = jd_parser.parse_jd(jd_path)
        
        # Calculate match
        match_results = similarity_calculator.calculate_overall_match(resume_data, jd_data)
        
        # Generate suggestions
        suggestions = career_suggestions_engine.generate_comprehensive_suggestions(
            resume_data, jd_data, match_results
        )
        
        return jsonify({
            'message': 'Full analysis completed',
            'resume_data': resume_data,
            'jd_data': jd_data,
            'match_results': match_results,
            'suggestions': suggestions
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# HISTORY & ANALYTICS ROUTES
# ============================================

@app.route('/api/history', methods=['GET'])
@jwt_required()
def get_history():
    """Get user's analysis history"""
    try:
        user_id = get_jwt_identity()
        
        analyses = Analysis.query.filter_by(user_id=user_id).order_by(Analysis.created_at.desc()).all()
        
        history = []
        for analysis in analyses:
            history.append({
                'id': analysis.id,
                'resume_filename': analysis.resume_filename,
                'jd_filename': analysis.jd_filename,
                'match_score': analysis.match_score,
                'created_at': analysis.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return jsonify({
            'history': history,
            'count': len(history)
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# UTILITY ROUTES
# ============================================

@app.route('/api/skills', methods=['GET'])
def get_skills():
    """Get all available skills in database"""
    from data.skills_database import get_all_skills, SKILL_CATEGORIES
    
    return jsonify({
        'all_skills': list(get_all_skills()),
        'categories': {k: list(v) for k, v in SKILL_CATEGORIES.items()},
        'total_count': len(get_all_skills())
    }), 200

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'AI Resume Analyzer API is running',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat()
    }), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'message': 'Welcome to AI Resume Analyzer & Career Coach API',
        'version': '1.0.0',
        'endpoints': {
            'auth': {
                'register': '/api/auth/register [POST]',
                'login': '/api/auth/login [POST]',
                'profile': '/api/auth/profile [GET]'
            },
            'analysis': {
                'upload_resume': '/api/upload/resume [POST]',
                'upload_jd': '/api/upload/jd [POST]',
                'analyze': '/api/analyze [POST]',
                'full_analysis': '/api/analyze/full [POST]'
            },
            'history': {
                'get_history': '/api/history [GET]'
            },
            'utility': {
                'get_skills': '/api/skills [GET]',
                'health': '/api/health [GET]'
            }
        }
    }), 200

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({'error': 'File too large. Maximum size is 10MB'}), 413

# ============================================
# RUN APPLICATION
# ============================================

if __name__ == '__main__':
    print("🚀 Starting AI Resume Analyzer & Career Coach API...")
    print("📊 API Documentation: http://localhost:5000/")
    print("🔧 Health Check: http://localhost:5000/api/health")
    
    app.run(debug=True, host='0.0.0.0', port=5000)