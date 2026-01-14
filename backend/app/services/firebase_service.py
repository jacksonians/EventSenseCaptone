"""
Firebase service for authentication and database operations.
"""
import firebase_admin
from firebase_admin import credentials, auth, firestore
from typing import Optional, Dict, Any
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class FirebaseService:
    """Firebase service for authentication and Firestore operations."""
    
    def __init__(self):
        self._auth = None
        self._db = None
        self._initialized = False
        self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK."""
        try:
            service_account = settings.get_firebase_service_account()
            
            if not service_account:
                logger.warning("Firebase service account not found. Firebase features will be disabled.")
                logger.warning("To enable Firebase, add config/firebase-service-account.json or set FIREBASE_SERVICE_ACCOUNT env variable.")
                return
            
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                cred = credentials.Certificate(service_account)
                firebase_admin.initialize_app(cred)
            
            self._auth = auth
            self._db = firestore.client()
            self._initialized = True
            logger.info("Firebase initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Firebase: {e}")
            logger.warning("Firebase features will be disabled.")
    
    @property
    def is_initialized(self) -> bool:
        """Check if Firebase is initialized."""
        return self._initialized
    
    @property
    def auth(self):
        """Get Firebase Auth instance."""
        if not self._initialized:
            raise RuntimeError("Firebase not initialized")
        return self._auth
    
    @property
    def db(self):
        """Get Firestore database instance."""
        if not self._initialized:
            raise RuntimeError("Firebase not initialized")
        return self._db
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify Firebase ID token and return user info.
        
        Args:
            token: Firebase ID token
            
        Returns:
            User information if token is valid, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot verify token")
            return None
        
        try:
            decoded_token = self._auth.verify_id_token(token)
            return {
                "uid": decoded_token["uid"],
                "email": decoded_token.get("email"),
                "email_verified": decoded_token.get("email_verified", False),
                "name": decoded_token.get("name"),
                "picture": decoded_token.get("picture"),
                "firebase": decoded_token.get("firebase", {})
            }
        except Exception as e:
            logger.error(f"Token verification failed: {e}")
            return None
    
    async def get_user(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user information by UID.
        
        Args:
            uid: Firebase user UID
            
        Returns:
            User information if found, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get user")
            return None
        
        try:
            user_record = self._auth.get_user(uid)
            return {
                "uid": user_record.uid,
                "email": user_record.email,
                "email_verified": user_record.email_verified,
                "display_name": user_record.display_name,
                "photo_url": user_record.photo_url,
                "disabled": user_record.disabled,
                "created_at": user_record.user_metadata.creation_timestamp,
                "last_sign_in": user_record.user_metadata.last_sign_in_timestamp
            }
        except Exception as e:
            logger.error(f"Failed to get user {uid}: {e}")
            return None
    
    async def create_user_document(self, uid: str, user_data: Dict[str, Any]) -> bool:
        """
        Create a user document in Firestore.
        
        Args:
            uid: Firebase user UID
            user_data: User data to store
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot create user document")
            return False
        
        try:
            doc_ref = self._db.collection("users").document(uid)
            doc_ref.set(user_data)
            logger.info(f"Created user document for {uid}")
            return True
        except Exception as e:
            logger.error(f"Failed to create user document for {uid}: {e}")
            return False
    
    async def get_user_document(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user document from Firestore.
        
        Args:
            uid: Firebase user UID
            
        Returns:
            User document if found, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get user document")
            return None
        
        try:
            doc_ref = self._db.collection("users").document(uid)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Failed to get user document for {uid}: {e}")
            return None
    
    async def update_user_document(self, uid: str, user_data: Dict[str, Any]) -> bool:
        """
        Update user document in Firestore.
        
        Args:
            uid: Firebase user UID
            user_data: User data to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update user document")
            return False
        
        try:
            doc_ref = self._db.collection("users").document(uid)
            doc_ref.update(user_data)
            logger.info(f"Updated user document for {uid}")
            return True
        except Exception as e:
            logger.error(f"Failed to update user document for {uid}: {e}")
            return False
    
    async def save_event(self, event_data: Dict[str, Any]) -> Optional[str]:
        """
        Save event to Firestore.
        
        Args:
            event_data: Event data to save
            
        Returns:
            Document ID if successful, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot save event")
            return None
        
        try:
            doc_ref = self._db.collection("events").add(event_data)
            doc_id = doc_ref[1].id
            logger.info(f"Saved event with ID: {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Failed to save event: {e}")
            return None
    
    async def get_user_events(self, uid: str) -> list:
        """
        Get all events for a user.
        
        Args:
            uid: Firebase user UID
            
        Returns:
            List of user events
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get user events")
            return []
        
        try:
            events_ref = self._db.collection("events")
            query = events_ref.where("user_id", "==", uid).order_by("created_at", direction=firestore.Query.DESCENDING)
            docs = query.stream()
            
            events = []
            for doc in docs:
                event_data = doc.to_dict()
                event_data["id"] = doc.id
                events.append(event_data)
            
            return events
        except Exception as e:
            logger.error(f"Failed to get events for user {uid}: {e}")
            return []
    
    async def update_event(self, event_id: str, user_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update an existing event in Firestore.
        
        Args:
            event_id: Firestore document ID of the event
            user_id: Firebase user UID (for ownership verification)
            update_data: Dictionary of fields to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update event")
            return False
        
        try:
            # Get the event document
            event_ref = self._db.collection("events").document(event_id)
            event_doc = event_ref.get()
            
            if not event_doc.exists:
                logger.error(f"Event {event_id} not found")
                return False
            
            # Verify ownership
            event_data = event_doc.to_dict()
            if event_data.get("user_id") != user_id:
                logger.error(f"User {user_id} does not own event {event_id}")
                return False
            
            # Add updated_at timestamp
            update_data["updated_at"] = firestore.SERVER_TIMESTAMP
            
            # Update the document
            event_ref.update(update_data)
            logger.info(f"Updated event {event_id} for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update event {event_id}: {e}")
            return False
    
    async def get_user_events(self, user_id: str) -> list:
        """
        Get all events for a user.
        
        Args:
            user_id: Firebase user UID
            
        Returns:
            List of user events
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get user events")
            return []
        
        try:
            events_ref = self._db.collection("events")
            # Simple query without ordering to avoid requiring a composite index
            # Frontend will handle sorting
            query = events_ref.where("user_id", "==", user_id)
            docs = query.stream()
            
            events = []
            for doc in docs:
                event_data = doc.to_dict()
                event_data["id"] = doc.id
                
                # Convert Firebase timestamps to ISO strings for API serialization
                if "created_at" in event_data and hasattr(event_data["created_at"], "isoformat"):
                    event_data["created_at"] = event_data["created_at"].isoformat()
                if "updated_at" in event_data and hasattr(event_data["updated_at"], "isoformat"):
                    event_data["updated_at"] = event_data["updated_at"].isoformat()
                
                events.append(event_data)
            
            logger.info(f"Retrieved {len(events)} events for user {user_id}")
            return events
            
        except Exception as e:
            logger.error(f"Failed to get events for user {user_id}: {e}")
            return []
    
    async def save_checklist(self, checklist_data: Dict[str, Any]) -> Optional[str]:
        """
        Save checklist to Firestore.
        
        Args:
            checklist_data: Checklist data to save
            
        Returns:
            Document ID if successful, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot save checklist")
            return None
        
        try:
            doc_ref = self._db.collection("checklists").add(checklist_data)
            doc_id = doc_ref[1].id
            logger.info(f"Saved checklist with ID: {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Failed to save checklist: {e}")
            return None
    
    async def update_checklist(self, checklist_id: str, user_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update an existing checklist in Firestore.
        
        Args:
            checklist_id: Firestore document ID of the checklist
            user_id: Firebase user UID (for ownership verification)
            update_data: Dictionary of fields to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update checklist")
            return False
        
        try:
            # Get the checklist document
            checklist_ref = self._db.collection("checklists").document(checklist_id)
            checklist_doc = checklist_ref.get()
            
            if not checklist_doc.exists:
                logger.error(f"Checklist {checklist_id} not found")
                return False
            
            # Verify ownership
            checklist_data = checklist_doc.to_dict()
            if checklist_data.get("user_id") != user_id:
                logger.error(f"User {user_id} does not own checklist {checklist_id}")
                return False
            
            # Add updated_at timestamp
            update_data["updated_at"] = firestore.SERVER_TIMESTAMP
            
            # Update the document
            checklist_ref.update(update_data)
            logger.info(f"Updated checklist {checklist_id} for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update checklist {checklist_id}: {e}")
            return False
    
    async def get_user_checklists(self, uid: str) -> list:
        """
        Get all checklists for a user.
        
        Args:
            uid: Firebase user UID
            
        Returns:
            List of user checklists
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get user checklists")
            return []
        
        try:
            checklists_ref = self._db.collection("checklists")
            query = checklists_ref.where("user_id", "==", uid).order_by("created_at", direction=firestore.Query.DESCENDING)
            docs = query.stream()
            
            checklists = []
            for doc in docs:
                checklist_data = doc.to_dict()
                checklist_data["id"] = doc.id
                
                # Convert Firebase timestamps to ISO strings for API serialization
                if "created_at" in checklist_data and hasattr(checklist_data["created_at"], "isoformat"):
                    checklist_data["created_at"] = checklist_data["created_at"].isoformat()
                if "updated_at" in checklist_data and hasattr(checklist_data["updated_at"], "isoformat"):
                    checklist_data["updated_at"] = checklist_data["updated_at"].isoformat()
                
                checklists.append(checklist_data)
            
            return checklists
        except Exception as e:
            logger.error(f"Failed to get checklists for user {uid}: {e}")
            return []
    
    async def update_checklist_item_status(
        self, 
        checklist_id: str, 
        item_id: str, 
        status: str, 
        user_id: str
    ) -> bool:
        """
        Update the status of a specific checklist item.
        
        Args:
            checklist_id: ID of the checklist
            item_id: ID of the item to update
            status: New status for the item
            user_id: User ID for verification
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update checklist item")
            return False
        
        try:
            logger.info(f"[Firebase] Attempting to update checklist {checklist_id}, item {item_id} to status {status}")
            
            # Get the checklist document
            checklist_ref = self._db.collection("checklists").document(checklist_id)
            checklist_doc = checklist_ref.get()
            
            if not checklist_doc.exists:
                logger.error(f"[Firebase] Checklist {checklist_id} not found in Firestore")
                return False
            
            checklist_data = checklist_doc.to_dict()
            logger.info(f"[Firebase] Checklist retrieved, has {len(checklist_data.get('items', []))} items")
            
            # Verify the checklist belongs to the user
            if checklist_data.get("user_id") != user_id:
                logger.error(f"[Firebase] Checklist {checklist_id} does not belong to user {user_id}, belongs to {checklist_data.get('user_id')}")
                return False
            
            # Update the specific item status
            items = checklist_data.get("items", [])
            item_found = False
            old_status = None
            
            for item in items:
                if item.get("id") == item_id:
                    old_status = item.get("status")
                    item["status"] = status
                    item_found = True
                    logger.info(f"[Firebase] Item {item_id} found, changing status from {old_status} to {status}")
                    break
            
            if not item_found:
                logger.error(f"[Firebase] Item {item_id} not found in checklist {checklist_id}. Available item IDs: {[item.get('id') for item in items]}")
                return False
            
            # Recalculate progress
            completed_tasks = sum(1 for item in items if item.get("status") == "completed")
            total_tasks = len(items)
            progress_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            
            logger.info(f"[Firebase] Recalculated progress: {completed_tasks}/{total_tasks} ({progress_percentage:.1f}%)")
            
            # Update the document
            checklist_ref.update({
                "items": items,
                "completed_tasks": completed_tasks,
                "progress_percentage": progress_percentage,
                "updated_at": firestore.SERVER_TIMESTAMP
            })
            
            logger.info(f"[Firebase] ✓ Successfully updated item {item_id} in checklist {checklist_id} to status {status}")
            return True
            
        except Exception as e:
            logger.error(f"[Firebase] Failed to update checklist item status: {e}", exc_info=True)
            return False

    # -------------------- SCHEDULE (separate collection) --------------------
    async def save_schedule(self, schedule_data: Dict[str, Any]) -> Optional[str]:
        """Save schedule to Firestore (creates new schedule document)."""
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot save schedule")
            return None
        try:
            # Firestore admin .add returns (DocumentReference, write_result)
            doc_ref, _write_result = self._db.collection("schedules").add(schedule_data)
            doc_id = doc_ref.id
            logger.info(f"Saved schedule with ID: {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Failed to save schedule: {e}")
            return None

    async def get_event_schedule(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve schedule for an event owned by user."""
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get schedule")
            return None
        try:
            schedules_ref = self._db.collection("schedules")
            query = schedules_ref.where("event_id", "==", event_id).where("user_id", "==", user_id)
            docs = list(query.stream())
            if not docs:
                return None
            # Assume first match
            doc = docs[0]
            data = doc.to_dict()
            data["id"] = doc.id
            
            # Convert Firebase timestamps to ISO strings for API serialization
            if "created_at" in data and hasattr(data["created_at"], "isoformat"):
                data["created_at"] = data["created_at"].isoformat()
            if "updated_at" in data and hasattr(data["updated_at"], "isoformat"):
                data["updated_at"] = data["updated_at"].isoformat()
            
            return data
        except Exception as e:
            logger.error(f"Failed to get schedule for event {event_id}: {e}")
            return None

    async def update_schedule(self, schedule_id: str, user_id: str, update_data: Dict[str, Any]) -> bool:
        """Update schedule if owned by user."""
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update schedule")
            return False
        try:
            schedule_ref = self._db.collection("schedules").document(schedule_id)
            schedule_doc = schedule_ref.get()
            if not schedule_doc.exists:
                logger.error(f"Schedule {schedule_id} not found")
                return False
            schedule_data = schedule_doc.to_dict()
            if schedule_data.get("user_id") != user_id:
                logger.error(f"User {user_id} does not own schedule {schedule_id}")
                return False
            update_data["updated_at"] = firestore.SERVER_TIMESTAMP
            schedule_ref.update(update_data)
            logger.info(f"Updated schedule {schedule_id} for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update schedule {schedule_id}: {e}")
            return False
    
    async def save_vendor_suggestion(self, suggestion_data: Dict[str, Any]) -> Optional[str]:
        """
        Save vendor suggestions to Firestore.
        
        Collection: vendor_suggestions
        Schema:
        {
            suggestion_id: "auto-generated",
            event_id: "event_xyz",
            user_id: "user_abc",
            created_at: Timestamp,
            requirements: {...},
            suggestions: [...],
            status: "pending" | "accepted" | "modified",
            user_selected_vendors: []
        }
        
        Args:
            suggestion_data: Vendor suggestion data
            
        Returns:
            Document ID if successful, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot save vendor suggestion")
            return None
        
        try:
            # Add server timestamp
            suggestion_data["created_at"] = firestore.SERVER_TIMESTAMP
            suggestion_data["status"] = "pending"
            suggestion_data["user_selected_vendors"] = []
            
            # Save to Firestore
            doc_ref = self._db.collection("vendor_suggestions").document()
            doc_ref.set(suggestion_data)
            doc_id = doc_ref.id
            
            logger.info(f"Saved vendor suggestion with ID: {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Failed to save vendor suggestion: {e}")
            return None
    
    async def get_vendor_suggestion(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the most recent vendor suggestion for an event.
        
        Args:
            event_id: Event ID
            user_id: User ID
            
        Returns:
            Vendor suggestion data if found, None otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot get vendor suggestion")
            return None
        
        try:
            suggestions_ref = self._db.collection("vendor_suggestions")
            query = suggestions_ref.where("event_id", "==", event_id).where("user_id", "==", user_id).order_by("created_at", direction=firestore.Query.DESCENDING).limit(1)
            docs = list(query.stream())
            
            if not docs:
                return None
            
            doc = docs[0]
            data = doc.to_dict()
            data["suggestion_id"] = doc.id
            
            # Convert Firebase timestamps to ISO strings
            if "created_at" in data and hasattr(data["created_at"], "isoformat"):
                data["created_at"] = data["created_at"].isoformat()
            
            return data
        except Exception as e:
            logger.error(f"Failed to get vendor suggestion for event {event_id}: {e}")
            return None
    
    async def update_vendor_suggestion(self, suggestion_id: str, user_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update vendor suggestion.
        
        Args:
            suggestion_id: Suggestion document ID
            user_id: User ID (for ownership verification)
            update_data: Data to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self._initialized:
            logger.warning("Firebase not initialized, cannot update vendor suggestion")
            return False
        
        try:
            suggestion_ref = self._db.collection("vendor_suggestions").document(suggestion_id)
            suggestion_doc = suggestion_ref.get()
            
            if not suggestion_doc.exists:
                logger.error(f"Vendor suggestion {suggestion_id} not found")
                return False
            
            suggestion_data = suggestion_doc.to_dict()
            if suggestion_data.get("user_id") != user_id:
                logger.error(f"User {user_id} does not own suggestion {suggestion_id}")
                return False
            
            suggestion_ref.update(update_data)
            logger.info(f"Updated vendor suggestion {suggestion_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update vendor suggestion {suggestion_id}: {e}")
            return False

# Global Firebase service instance
firebase_service = FirebaseService()
