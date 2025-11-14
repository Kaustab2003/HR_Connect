import streamlit as st
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth, get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def upload_document(employee_id: str, file, doc_type: str, expiry_date=None) -> dict:
    """
    Upload a document to Supabase Storage and create a database record.
    
    Handles file upload, database record creation, and error cases with proper cleanup.
    Uses admin client to bypass RLS where necessary.
    
    Args:
        employee_id: ID of the employee uploading the document
        file: File object from Streamlit's file_uploader
        doc_type: Type of document (e.g., 'resume', 'id_proof')
        expiry_date: Optional expiry date for the document (datetime.date)
        
    Returns:
        dict: {
            "success": bool, 
            "message": str, 
            "file_url": Optional[str],
            "document_id": Optional[str],
            "error": Optional[str]
        }
    """
    # Initialize variables to None for cleanup
    filename = None
    supabase_admin = None
    
    try:
        # Initialize admin client
        supabase_admin = get_supabase_client(use_admin=True)
        if not supabase_admin:
            return {
                "success": False,
                "message": "Failed to initialize database client",
                "error": "Database connection error"
            }

        # Validate input
        if not file or not hasattr(file, 'read'):
            return {
                "success": False,
                "message": "Invalid file provided",
                "error": "No file or invalid file object"
            }

        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_ext = os.path.splitext(getattr(file, 'name', 'file'))[1].lower()
        filename = f"{employee_id}/{doc_type}_{timestamp}{file_ext}"
        
        # Read file content
        file_content = file.read()
        if not file_content:
            return {
                "success": False,
                "message": "File is empty",
                "error": "Empty file content"
            }

        file_type = getattr(file, 'type', 'application/octet-stream')

        # Create directory if it doesn't exist
        try:
            supabase_admin.storage.from_("documents").list(path=f"{employee_id}/")
        except Exception:
            # Directory doesn't exist, will be created on first file upload
            pass

        # Upload file to storage
        try:
            upload_response = supabase_admin.storage.from_("documents").upload(
                file=file_content,
                path=filename,
                file_options={
                    "content-type": file_type,
                    "x-upsert": "true"
                }
            )
            
            if not upload_response:
                raise Exception("No response from storage service")

        except Exception as e:
            error_msg = str(e).lower()
            if "duplicate" in error_msg:
                return {
                    "success": False,
                    "message": "A file with this name already exists",
                    "error": "Duplicate file"
                }
            raise

        # Get public URL
        file_url = supabase_admin.storage.from_("documents").get_public_url(filename)
        
        # Prepare document data for direct insertion
        document_data = {
            'employee_id': employee_id,
            'doc_name': doc_type,
            'file_url': file_url,
            'created_at': datetime.utcnow().isoformat() + 'Z',  # ISO 8601 format with timezone
            'updated_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        if expiry_date:
            if hasattr(expiry_date, 'strftime'):
                document_data['expiry_date'] = expiry_date.strftime('%Y-%m-%d')
            else:
                document_data['expiry_date'] = str(expiry_date)

        # Insert document record directly into the database
        result = supabase_admin.table('documents').insert(document_data).execute()
        
        # Check if the insert was successful
        if not hasattr(result, 'data') or not result.data:
            raise Exception("Failed to create document record")
            
        # Get the ID of the inserted document
        document_id = result.data[0].get('id') if result.data else None

        return {
            "success": True,
            "message": "Document uploaded successfully!",
            "file_url": file_url,
            "document_id": document_id
        }

    except Exception as e:
        # Cleanup uploaded file if there was an error
        if filename and supabase_admin:
            try:
                supabase_admin.storage.from_("documents").remove([filename])
            except Exception as cleanup_error:
                print(f"Warning: Failed to clean up file: {str(cleanup_error)}")
        
        # Prepare error message
        error_msg = str(e).lower()
        if any(term in error_msg for term in ["permission", "denied", "unauthorized"]):
            user_msg = "Permission denied. Please check your storage bucket policies."
        elif "network" in error_msg or "connection" in error_msg:
            user_msg = "Network error. Please check your internet connection."
        else:
            user_msg = f"Error uploading document: {str(e)}"

        return {
            "success": False,
            "message": user_msg,
            "error": str(e)
        }

@require_auth()
def show():
    st.title("Document Management")
    
    user = get_current_user()
    supabase = get_supabase_client()
    
    # Check if user is HR/Admin
    is_hr_or_admin = user.get('role') in ['admin', 'hr']
    
    # Upload Document Section
    with st.expander("Upload New Document"):
        with st.form(key='document_upload_form'):
            col1, col2 = st.columns(2)
            
            with col1:
                doc_type = st.selectbox(
                    "Document Type",
                    ["Resume", "ID Proof", "Address Proof", "Educational Certificate", "Experience Letter", "Other"]
                )
                
                selected_employee_id = user['id']
                if is_hr_or_admin:
                    # If admin, allow selecting employee
                    employees_result = supabase.table('employees').select('id, name').execute()
                    employees_list = employees_result.data if hasattr(employees_result, 'data') else []
                    if employees_list:
                        employee_options = {e['id']: e['name'] for e in employees_list}
                        selected_employee_id = st.selectbox(
                            "Employee",
                            options=list(employee_options.keys()),
                            format_func=lambda x: employee_options[x],
                            index=0
                        )
                employee_id = selected_employee_id
                
            with col2:
                file = st.file_uploader("Choose a file", type=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'])
                has_expiry = st.checkbox("Has expiry date?")
                expiry_date = None
                if has_expiry:
                    expiry_date = st.date_input("Expiry Date", min_value=datetime.now())
            
            submitted = st.form_submit_button("Upload Document")
            
            if submitted and file is not None:
                with st.spinner('Uploading document...'):
                    result = upload_document(employee_id, file, doc_type, expiry_date)
                    if result.get('success'):
                        st.success(result['message'])
                        # Force a rerun to refresh the document list
                        st.rerun()
                    else:
                        st.error(result.get('message', 'Failed to upload document'))
    
    # Document List Section
    st.subheader("My Documents" if not is_hr_or_admin else "All Documents")
    
    # Get documents - all for admins, only user's for regular users
    documents = []
    try:
        if is_hr_or_admin:
            # For admins, get all documents with employee names
            st.write("Fetching all documents...")
            result = supabase.table('documents') \
                .select('*') \
                .order('created_at', desc=True) \
                .execute()
            
            documents = result.data if hasattr(result, 'data') else []
            st.write(f"Found {len(documents)} documents in database")
            
            if documents:
                # Get employee details for all documents
                employee_ids = list(set([str(doc.get('employee_id')) for doc in documents if doc.get('employee_id')]))
                employees = {}
                if employee_ids:
                    try:
                        emp_result = supabase.table('employees') \
                            .select('id, name') \
                            .in_('id', employee_ids) \
                            .execute()
                        if hasattr(emp_result, 'data'):
                            employees = {str(emp['id']): emp for emp in emp_result.data}
                    except Exception as emp_err:
                        st.error(f"Error fetching employee details: {str(emp_err)}")
                
                # Add employee info to each document
                for doc in documents:
                    doc['employee_info'] = employees.get(str(doc.get('employee_id')), {'name': 'Unknown'})
        else:
            # For regular users, only get their documents
            st.write(f"Fetching your documents...")
            result = supabase.table('documents') \
                .select('*') \
                .eq('employee_id', user['id']) \
                .order('created_at', desc=True) \
                .execute()
            documents = result.data if hasattr(result, 'data') else []
            st.write(f"Found {len(documents)} of your documents")
            
    except Exception as e:
        st.error(f"❌ Error fetching documents: {str(e)}")
        st.warning("Please check your internet connection and try again.")
        documents = []
    
    if documents:
        st.write(f"📄 Showing {len(documents)} document{'s' if len(documents) != 1 else ''}")
        
        for doc in documents:
            with st.container():
                col1, col2, col3 = st.columns([4, 1, 1])
                
                with col1:
                    # Show document info with employee name for admins
                    if is_hr_or_admin:
                        emp_name = doc.get('employee_info', {}).get('name', 'Unknown')
                        st.subheader(f"{doc.get('doc_name', 'Untitled Document')}")
                        st.caption(f"👤 Employee: {emp_name}")
                    else:
                        st.subheader(doc.get('doc_name', 'Untitled Document'))
                    
                    # Format upload date
                    upload_date = doc.get('created_at')
                    if upload_date:
                        try:
                            if 'T' in upload_date:
                                upload_date = datetime.strptime(upload_date.split('T')[0], '%Y-%m-%d').date()
                                st.caption(f"📅 Uploaded on: {upload_date.strftime('%B %d, %Y')}")
                            else:
                                st.caption(f"📅 Uploaded: {upload_date}")
                        except Exception as date_err:
                            logger.warning(f"Error parsing upload date: {date_err}")
                            st.caption(f"📅 Uploaded: {upload_date}")
                    
                    # Show expiry date if exists
                    if doc.get('expiry_date'):
                        try:
                            expiry = doc['expiry_date']
                            if isinstance(expiry, str):
                                if 'T' in expiry:
                                    expiry = datetime.strptime(expiry.split('T')[0], '%Y-%m-%d').date()
                                else:
                                    expiry = datetime.strptime(expiry, '%Y-%m-%d').date()
                            
                            days_until_expiry = (expiry - datetime.now().date()).days
                            
                            if days_until_expiry < 0:
                                st.error(f"⚠️ Expired on {expiry.strftime('%b %d, %Y')}")
                            elif days_until_expiry <= 30:
                                st.warning(f"⚠️ Expires in {days_until_expiry} day{'s' if days_until_expiry != 1 else ''} ({expiry.strftime('%b %d, %Y')})")
                            else:
                                st.info(f"✓ Expires on {expiry.strftime('%b %d, %Y')}")
                        except Exception as date_err:
                            logger.error(f"Error parsing expiry date: {date_err}")
                            st.warning(f"⚠️ Invalid expiry date format: {doc['expiry_date']}")
                
                with col2:
                    if doc.get('file_url'):
                        st.markdown(f"[📄 View]({doc['file_url']} 'Open document')", unsafe_allow_html=True)
                    else:
                        st.warning("No file URL")
                
                with col3:
                    if st.button("🗑️ Delete", key=f"del_{doc['id']}"):
                        try:
                            # Delete from database
                            delete_result = supabase.table('documents').delete().eq('id', doc['id']).execute()
                            if hasattr(delete_result, 'data') and delete_result.data:
                                st.success("✅ Document deleted successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to delete document from database")
                        except Exception as del_err:
                            logger.error(f"Error deleting document: {del_err}")
                            st.error(f"❌ Error deleting document: {str(del_err)}")
                
                st.divider()
    else:
        st.info("📭 No documents found. Upload a document using the form above.")
        return
    
    # Document Expiry Report (for HR/Admin)
    if is_hr_or_admin:
        st.subheader("Document Expiry Report")
        
        # Get all documents with expiry dates
        # First get all documents
        all_docs = supabase.table('documents') \
            .select('*') \
            .order('expiry_date') \
            .execute()
        
        expiring_docs_data = all_docs.data if hasattr(all_docs, 'data') else []
        
        # Filter out documents without expiry dates
        expiring_docs = [doc for doc in expiring_docs_data if doc.get('expiry_date')]
        
        # Get employee details for each document
        if expiring_docs:
            employee_ids = list(set([doc['employee_id'] for doc in expiring_docs]))
            employees = supabase.table('employees') \
                .select('id, name, email') \
                .in_('id', employee_ids) \
                .execute()
            
            employees_data = employees.data if hasattr(employees, 'data') else []
            employee_map = {emp['id']: emp for emp in employees_data}
            
            # Add employee data to each document
            for doc in expiring_docs:
                doc['employees'] = employee_map.get(doc['employee_id'], {'name': 'Unknown', 'email': 'Unknown'})
        
        if expiring_docs:
            # Filter documents expiring in the next 30 days
            soon_expiring = []
            for doc in expiring_docs:
                expiry = datetime.strptime(doc['expiry_date'], '%Y-%m-%d').date()
                days_until_expiry = (expiry - datetime.now().date()).days
                
                if 0 <= days_until_expiry <= 30:  # Next 30 days
                    employee_info = doc.get('employees', {})
                    soon_expiring.append({
                        'Employee': employee_info.get('name', 'Unknown'),
                        'Email': employee_info.get('email', 'Unknown'),
                        'Document': doc.get('doc_name', 'Unknown'),
                        'Expiry Date': doc.get('expiry_date', 'N/A'),
                        'Days Until Expiry': days_until_expiry
                    })
            
            if soon_expiring:
                df = pd.DataFrame(soon_expiring)
                st.dataframe(
                    df,
                    use_container_width=True,
                    column_config={
                        "Employee": "Employee",
                        "Email": "Email",
                        "Document": "Document",
                        "Expiry Date": "Expiry Date",
                        "Days Until Expiry": st.column_config.ProgressColumn(
                            "Days Until Expiry",
                            format="%d",
                            min_value=0,
                            max_value=30
                        )
                    }
                )
                
                # Send reminder emails (placeholder)
                if st.button("Send Expiry Reminders"):
                    # This would typically call your email service
                    st.success(f"Reminders sent to {len(soon_expiring)} employees!")
            else:
                st.info("No documents expiring in the next 30 days.")

if __name__ == "__main__":
    show()
