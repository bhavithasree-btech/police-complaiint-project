import firebase_admin
from firebase_admin import credentials, firestore
import datetime
import random
import string

# Global Firestore DB client
db = None

def init_firebase():
    global db
    # Check if firebase is already initialized to prevent errors on reload
    if not firebase_admin._apps:
        try:
            # We look for serviceAccountKey.json in the current working directory.
            # The user downloads this from Firebase Console: Settings -> Service Accounts -> Generate new private key.
            cred = credentials.Certificate("serviceAccountKey.json")
            firebase_admin.initialize_app(cred)
        except Exception as e:
            print(f"Warning: Could not initialize Firebase Admin SDK with serviceAccountKey.json: {e}")
            print("Falling back to application default credentials / mockup client.")
            try:
                firebase_admin.initialize_app()
            except Exception:
                pass
    try:
        db = firestore.client()
    except Exception as e:
        print(f"Error: Firebase Firestore Client could not be created. {e}")
        db = None

def generate_complaint_id():
    date_str = datetime.datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"COMP-{date_str}-{random_str}"

# --- USER OPERATIONS ---

def create_user(name, email, mobile, password_hash, role='student'):
    """Creates a new user document in Firestore."""
    user_ref = db.collection('users').document()
    user_data = {
        'id': user_ref.id,
        'name': name,
        'email': email,
        'mobile': mobile,
        'password_hash': password_hash,
        'role': role,
        'created_at': datetime.datetime.utcnow()
    }
    # Check if email exists
    existing = db.collection('users').where('email', '==', email).get()
    if existing:
        raise ValueError("Email already registered")
        
    user_ref.set(user_data)
    return user_data

def get_user_by_email(email):
    """Finds a user by email."""
    users = db.collection('users').where('email', '==', email).limit(1).get()
    if users:
        return users[0].to_dict()
    return None

def get_user_by_id(user_id):
    """Finds a user by Firestore document ID."""
    doc = db.collection('users').document(user_id).get()
    if doc.exists:
        return doc.to_dict()
    return None

def update_user_profile(user_id, name, mobile):
    """Updates user profile data."""
    db.collection('users').document(user_id).update({
        'name': name,
        'mobile': mobile
    })

# --- COMPLAINT OPERATIONS ---

def create_complaint(title, description, category, anonymous, file_path, user_id=None):
    """Creates a new complaint document in Firestore."""
    complaint_id = generate_complaint_id()
    complaint_ref = db.collection('complaints').document(complaint_id)
    
    complaint_data = {
        'id': complaint_id,
        'user_id': user_id,  # Will be None if anonymous
        'title': title,
        'description': description,
        'category': category,
        'anonymous': anonymous,
        'file_path': file_path,
        'status': 'Submitted',
        'created_at': datetime.datetime.utcnow(),
        'updated_at': datetime.datetime.utcnow()
    }
    complaint_ref.set(complaint_data)
    return complaint_id

def get_complaint_by_id(complaint_id):
    """Fetches a specific complaint."""
    doc = db.collection('complaints').document(complaint_id).get()
    if doc.exists:
        return doc.to_dict()
    return None

def get_all_complaints():
    """Fetches all complaints (with user details joined if not anonymous)."""
    complaints_docs = db.collection('complaints').order_by('created_at', direction=firestore.Query.DESCENDING).get()
    complaints = []
    for doc in complaints_docs:
        c = doc.to_dict()
        # Fetch username if user_id exists and not anonymous
        c['user_name'] = 'Anonymous'
        if not c.get('anonymous') and c.get('user_id'):
            user = get_user_by_id(c['user_id'])
            if user:
                c['user_name'] = user['name']
        complaints.append(c)
    return complaints

def get_complaints_by_user(user_id):
    """Fetches complaints submitted by a specific logged-in student."""
    docs = db.collection('complaints').where('user_id', '==', user_id).order_by('created_at', direction=firestore.Query.DESCENDING).get()
    return [doc.to_dict() for doc in docs]

def update_complaint_status(complaint_id, status):
    """Updates status of a complaint."""
    db.collection('complaints').document(complaint_id).update({
        'status': status,
        'updated_at': datetime.datetime.utcnow()
    })

# --- COMMENT OPERATIONS ---

def add_comment(complaint_id, user_id, comment_text):
    """Adds an admin feedback comment."""
    comment_ref = db.collection('comments').document()
    comment_ref.set({
        'id': comment_ref.id,
        'complaint_id': complaint_id,
        'user_id': user_id,
        'comment_text': comment_text,
        'created_at': datetime.datetime.utcnow()
    })

def get_comments_by_complaint(complaint_id):
    """Gets all updates for a complaint."""
    docs = db.collection('comments').where('complaint_id', '==', complaint_id).order_by('created_at', direction=firestore.Query.DESCENDING).get()
    comments = []
    for doc in docs:
        c = doc.to_dict()
        # Convert timestamp to string for display template
        if 'created_at' in c and c['created_at']:
            c['created_at'] = c['created_at'].strftime("%Y-%m-%d %H:%M:%S")
        comments.append(c)
    return comments

# --- NOTIFICATION OPERATIONS ---

def add_notification(user_id, complaint_id, message):
    """Creates a user notification."""
    notif_ref = db.collection('notifications').document()
    notif_ref.set({
        'id': notif_ref.id,
        'user_id': user_id,
        'complaint_id': complaint_id,
        'message': message,
        'read_status': 0,
        'created_at': datetime.datetime.utcnow()
    })

def get_notifications_by_user(user_id):
    """Gets all user alerts."""
    docs = db.collection('notifications').where('user_id', '==', user_id).order_by('created_at', direction=firestore.Query.DESCENDING).get()
    notifs = []
    for doc in docs:
        n = doc.to_dict()
        if 'created_at' in n and n['created_at']:
            n['created_at'] = n['created_at'].strftime("%Y-%m-%d %H:%M:%S")
        notifs.append(n)
    return notifs

def mark_notification_read(notification_id, user_id):
    """Marks a notification as read."""
    db.collection('notifications').document(notification_id).update({
        'read_status': 1
    })

def get_unread_notifications_count(user_id):
    """Counts unread alerts."""
    docs = db.collection('notifications').where('user_id', '==', user_id).where('read_status', '==', 0).get()
    return len(docs)
