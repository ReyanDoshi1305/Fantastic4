import firebase_admin
from firebase_admin import credentials, storage
import uuid

# Initialize Firebase (do this once at app startup)
cred = credentials.Certificate("firebase_credentials.json")
firebase_admin.initialize_app(cred, {
    'storageBucket': 'guardiangrovers.appspot.com'   # replace with your bucket name
})

bucket = storage.bucket()


def upload_image_to_firebase(file, filename: str):
    """
    Uploads a file object to Firebase Storage and returns the public URL.
    """
    # Create unique filename (avoid collisions)
    unique_filename = f"{uuid.uuid4()}_{filename}"
    blob = bucket.blob(unique_filename)

    # Upload file
    blob.upload_from_file(file, content_type="image/jpeg")

    # Make it public (or you can use signed URLs)
    blob.make_public()
    return blob.public_url
