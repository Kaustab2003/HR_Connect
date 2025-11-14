import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth, get_current_user
from utils.geolocation import (
    get_address_from_coordinates,
    get_coordinates_from_address,
    get_location_by_ip,
    format_location_string,
    is_within_radius,
    calculate_distance,
    get_location_info
)

def get_user_location():
    """
    Get user's current location using free methods.
    Primary: IP-based location (always works, server-side)
    Optional: Manual coordinates entry for GPS accuracy
    """
    # Try IP-based location first (most reliable in Streamlit)
    try:
        ip_location = get_location_by_ip()
        if ip_location:
            # Try to get address from coordinates
            address = get_address_from_coordinates(
                ip_location['latitude'], 
                ip_location['longitude']
            )
            
            return {
                'latitude': ip_location['latitude'],
                'longitude': ip_location['longitude'],
                'city': ip_location.get('city'),
                'country': ip_location.get('country'),
                'region': ip_location.get('region'),
                'address': address,
                'method': 'ip',
                'formatted': address if address else f"{ip_location.get('city', 'Unknown')}, {ip_location.get('region', '')}, {ip_location.get('country', 'Unknown')} ({ip_location['latitude']:.6f}, {ip_location['longitude']:.6f})"
            }
    except Exception as e:
        print(f"Location error: {str(e)}")
    
    return None

@require_auth()
def show():
    st.title("Attendance Management")
    
    user = get_current_user()
    supabase = get_supabase_client()
    today = date.today().isoformat()
    
    # Check if user is HR/Admin
    is_hr_or_admin = user.get('role') in ['admin', 'hr']
    
    # Office location configuration (from config or environment)
    from config import OFFICE_LATITUDE, OFFICE_LONGITUDE, ATTENDANCE_RADIUS_KM, ENABLE_LOCATION_VERIFICATION
    
    OFFICE_LAT = float(OFFICE_LATITUDE) if OFFICE_LATITUDE else None
    OFFICE_LON = float(OFFICE_LONGITUDE) if OFFICE_LONGITUDE else None
    ALLOWED_RADIUS = ATTENDANCE_RADIUS_KM
    
    # Get today's attendance for the current user
    attendance_result = supabase.table('attendance') \
        .select('*') \
        .eq('employee_id', user['id']) \
        .eq('date', today) \
        .execute()
    
    attendance = attendance_result.data if hasattr(attendance_result, 'data') else []
    
    # Punch In/Out Section
    st.subheader("Today's Attendance")
    
    # Location info
    st.info("📍 **Free Location Service**: Your location is detected using IP-based geolocation (free, no API key required). For more accuracy, you can enter GPS coordinates manually.")
    
    # Check if user has punched in today
    has_attendance = attendance and len(attendance) > 0
    has_punched_in = has_attendance and attendance[0].get('punch_in')
    has_punched_out = has_attendance and attendance[0].get('punch_out')
    
    if not has_punched_in:
        # Get location using free IP-based method
        with st.spinner("📍 Getting your location..."):
            location = get_user_location()
        
        # Manual location entry option
        manual_location = None
        use_manual = False
        
        # Show location info and options
        if location:
            st.success(f"📍 Detected Location: {location.get('formatted', 'Location captured')}")
            st.caption(f"Method: IP-based location (City: {location.get('city', 'Unknown')}, Country: {location.get('country', 'Unknown')})")
            
            # Option to enter manual location or coordinates
            with st.expander("📍 Use different location (optional)"):
                use_manual = st.checkbox("Enter location manually")
                if use_manual:
                    manual_option = st.radio(
                        "Location entry method:",
                        ["Enter address/text", "Enter coordinates (GPS)"],
                        horizontal=True
                    )
                    
                    if manual_option == "Enter address/text":
                        manual_location = st.text_input(
                            "Location:", 
                            placeholder="e.g., Office, Home, Remote, Client Site, 123 Main St, City"
                        )
                        if manual_location:
                            # Try to geocode the address
                            coords = get_coordinates_from_address(manual_location)
                            if coords:
                                st.info(f"📍 Coordinates: {coords[0]:.6f}, {coords[1]:.6f}")
                    else:
                        col_lat, col_lon = st.columns(2)
                        with col_lat:
                            manual_lat = st.number_input("Latitude", value=0.0, format="%.6f")
                        with col_lon:
                            manual_lon = st.number_input("Longitude", value=0.0, format="%.6f")
                        
                        if manual_lat != 0.0 and manual_lon != 0.0:
                            address = get_address_from_coordinates(manual_lat, manual_lon)
                            manual_location = format_location_string(manual_lat, manual_lon, address)
                            location = {
                                'latitude': manual_lat,
                                'longitude': manual_lon,
                                'address': address,
                                'formatted': manual_location,
                                'method': 'manual_gps'
                            }
            
            # Check if within office radius (if office location is set and verification is enabled)
            if not use_manual and ENABLE_LOCATION_VERIFICATION and OFFICE_LAT and OFFICE_LON and location:
                within_radius = is_within_radius(
                    location['latitude'], 
                    location['longitude'],
                    OFFICE_LAT,
                    OFFICE_LON,
                    ALLOWED_RADIUS
                )
                
                distance = calculate_distance(
                    location['latitude'], 
                    location['longitude'],
                    OFFICE_LAT,
                    OFFICE_LON
                )
                
                if within_radius:
                    st.success(f"✅ You are within {ALLOWED_RADIUS} km of the office ({distance:.2f} km away)")
                else:
                    st.warning(f"⚠️ You are {distance:.2f} km away from the office (allowed: {ALLOWED_RADIUS} km)")
                    st.info("💡 Note: IP-based location may not be as accurate as GPS. You can enter your exact coordinates manually above.")
        else:
            st.warning("⚠️ Could not determine your location automatically.")
            st.info("💡 Please enter your location manually below.")
            
            manual_option = st.radio(
                "Location entry method:",
                ["Enter address/text", "Enter coordinates (GPS)"],
                horizontal=True
            )
            
            if manual_option == "Enter address/text":
                manual_location = st.text_input(
                    "Location:", 
                    placeholder="e.g., Office, Home, Remote, Client Site, 123 Main St, City"
                )
            else:
                col_lat, col_lon = st.columns(2)
                with col_lat:
                    manual_lat = st.number_input("Latitude", value=0.0, format="%.6f")
                with col_lon:
                    manual_lon = st.number_input("Longitude", value=0.0, format="%.6f")
                
                if manual_lat != 0.0 and manual_lon != 0.0:
                    address = get_address_from_coordinates(manual_lat, manual_lon)
                    manual_location = format_location_string(manual_lat, manual_lon, address)
                    location = {
                        'latitude': manual_lat,
                        'longitude': manual_lon,
                        'address': address,
                        'formatted': manual_location,
                        'method': 'manual_gps'
                    }
        
        # Determine final location to use
        if use_manual and manual_location:
            final_location_str = manual_location
            final_location = location if 'latitude' in location else None
        elif location:
            final_location_str = location.get('formatted', 'Location captured')
            final_location = location
        elif manual_location:
            final_location_str = manual_location
            final_location = None
        else:
            final_location_str = "Location not available"
            final_location = None
        
        # Punch In button
        col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
        with col_btn1:
            punch_in_clicked = st.button("✅ Punch In", type="primary", use_container_width=True)
        
        if punch_in_clicked:
            # Get fresh location at punch-in time
            if not use_manual:
                location = get_user_location()
                if location:
                    final_location_str = location.get('formatted', 'Location captured')
                    final_location = location
            
            attendance_data = {
                'employee_id': user['id'],
                'date': today,
                'punch_in': datetime.now().strftime('%H:%M:%S'),
                'status': 'present',
                'location': final_location_str
            }
            
            # Add coordinates if available (for future distance calculations)
            if final_location and 'latitude' in final_location and 'longitude' in final_location:
                try:
                    attendance_data['latitude'] = float(final_location['latitude'])
                    attendance_data['longitude'] = float(final_location['longitude'])
                except:
                    pass  # Skip if conversion fails
            
            # Insert or update attendance record
            try:
                if has_attendance:
                    supabase.table('attendance') \
                        .update(attendance_data) \
                        .eq('id', attendance[0]['id']) \
                        .execute()
                else:
                    supabase.table('attendance').insert(attendance_data).execute()
                
                st.success("✅ Punched in successfully!")
                st.balloons()
                st.rerun()
            except Exception as e:
                st.error(f"Error saving attendance: {str(e)}")
    
    elif has_punched_in and not has_punched_out:
        # Get location for punch out
        with st.spinner("📍 Getting your location..."):
            location = get_user_location()
        
        if location:
            st.info(f"📍 Current Location: {location.get('formatted', 'Location captured')}")
        
        # Manual location option for punch out
        use_manual_punchout = st.checkbox("Use different location for punch out", key="manual_punchout")
        manual_punchout_location = None
        
        if use_manual_punchout:
            manual_option = st.radio(
                "Location entry method:",
                ["Enter address/text", "Enter coordinates (GPS)"],
                horizontal=True,
                key="punchout_location_method"
            )
            
            if manual_option == "Enter address/text":
                manual_punchout_location = st.text_input(
                    "Punch Out Location:", 
                    placeholder="e.g., Office, Home, Remote, Client Site",
                    key="punchout_location_text"
                )
            else:
                col_lat, col_lon = st.columns(2)
                with col_lat:
                    manual_lat = st.number_input("Latitude", value=0.0, format="%.6f", key="punchout_lat")
                with col_lon:
                    manual_lon = st.number_input("Longitude", value=0.0, format="%.6f", key="punchout_lon")
                
                if manual_lat != 0.0 and manual_lon != 0.0:
                    address = get_address_from_coordinates(manual_lat, manual_lon)
                    manual_punchout_location = format_location_string(manual_lat, manual_lon, address)
                    location = {
                        'latitude': manual_lat,
                        'longitude': manual_lon,
                        'address': address,
                        'formatted': manual_punchout_location,
                        'method': 'manual_gps'
                    }
        
        # Punch Out button
        col_btn1, col_btn2 = st.columns([1, 3])
        with col_btn1:
            punch_out_clicked = st.button("🚪 Punch Out", type="primary", use_container_width=True)
        
        if punch_out_clicked:
            # Get fresh location at punch-out time
            if not use_manual_punchout:
                location = get_user_location()
            
            # Calculate working hours
            punch_in_str = attendance[0]['punch_in']
            if isinstance(punch_in_str, str):
                try:
                    punch_in = datetime.strptime(punch_in_str, '%H:%M:%S').time()
                except:
                    punch_in = datetime.now().time()
            else:
                punch_in = punch_in_str
            punch_out = datetime.now().time()
            
            # Prepare location string
            if use_manual_punchout and manual_punchout_location:
                location_str = manual_punchout_location
                final_location = location if 'latitude' in location else None
            elif location:
                location_str = location.get('formatted', f"{location.get('latitude', 'N/A')}, {location.get('longitude', 'N/A')}")
                final_location = location
            else:
                location_str = attendance[0].get('location', 'Location not available')
                final_location = None
            
            # Update attendance record
            try:
                update_data = {
                    'punch_out': punch_out.strftime('%H:%M:%S'),
                    'location': location_str
                }
                
                # Add coordinates if available (update with punch-out location)
                if final_location and 'latitude' in final_location and 'longitude' in final_location:
                    try:
                        update_data['latitude'] = float(final_location['latitude'])
                        update_data['longitude'] = float(final_location['longitude'])
                    except:
                        pass
                
                supabase.table('attendance') \
                    .update(update_data) \
                    .eq('id', attendance[0]['id']) \
                    .execute()
                
                # Calculate and show working hours
                punch_in_dt = datetime.combine(date.today(), punch_in)
                punch_out_dt = datetime.combine(date.today(), punch_out)
                working_hours = (punch_out_dt - punch_in_dt).total_seconds() / 3600
                
                st.success("✅ Punched out successfully!")
                st.info(f"⏰ Working hours today: {working_hours:.2f} hours")
                st.balloons()
                st.rerun()
            except Exception as e:
                st.error(f"Error updating attendance: {str(e)}")
    
    # Show today's attendance status
    if has_attendance:
        att = attendance[0]
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Status", att.get('status', 'Not marked').title())
        with col2:
            st.metric("Punch In", att.get('punch_in', '--:--:--'))
        with col3:
            st.metric("Punch Out", att.get('punch_out', '--:--:--'))
        
        if att.get('location'):
            st.write(f"Location: {att['location']}")
    
    # Show attendance calendar for the current month
    st.subheader("My Attendance This Month")
    
    # Get first and last day of current month
    today = date.today()
    first_day = today.replace(day=1)
    # Calculate last day of month
    if first_day.month == 12:
        last_day = date(first_day.year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(first_day.year, first_day.month + 1, 1) - timedelta(days=1)
    
    # Get attendance for the month
    monthly_attendance_result = supabase.table('attendance') \
        .select('*') \
        .eq('employee_id', user['id']) \
        .gte('date', first_day.isoformat()) \
        .lte('date', last_day.isoformat()) \
        .execute()
    
    monthly_attendance = monthly_attendance_result.data if hasattr(monthly_attendance_result, 'data') else []
    
    # Create a calendar view
    calendar = []
    current = first_day
    
    while current <= last_day:
        day_attendance = next((a for a in monthly_attendance 
                             if a['date'] == current.isoformat()), None)
        
        calendar.append({
            'Date': current,
            'Day': current.strftime('%a'),
            'Status': day_attendance['status'].title() if day_attendance else 'Absent',
            'Punch In': day_attendance.get('punch_in', '--:--') if day_attendance else '--:--',
            'Punch Out': day_attendance.get('punch_out', '--:--') if day_attendance else '--:--'
        })
        
        current += timedelta(days=1)
    
    if calendar:
        df = pd.DataFrame(calendar)
        st.dataframe(
            df,
            use_container_width=True,
            column_config={
                "Date": st.column_config.DateColumn("Date"),
                "Day": "Day",
                "Status": "Status",
                "Punch In": "Punch In",
                "Punch Out": "Punch Out"
            },
            hide_index=True
        )
    
    # Admin/HR View
    if is_hr_or_admin:
        st.subheader("Team Attendance")
        
        # Get all employees
        employees_result = supabase.table('employees') \
            .select('id, name, email') \
            .execute()
        employees = employees_result.data if hasattr(employees_result, 'data') else []
        
        # Select employee to view
        employee_options = {e['id']: f"{e['name']} ({e['email']})" for e in employees}
        selected_employee = st.selectbox(
            "Select Employee",
            options=list(employee_options.keys()),
            format_func=lambda x: employee_options[x]
        )
        
        # Date range selector
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=first_day)
        with col2:
            end_date = st.date_input("End Date", value=last_day)
        
        if st.button("View Attendance"):
            # Get attendance for selected employee and date range
            employee_attendance_result = supabase.table('attendance') \
                .select('*') \
                .eq('employee_id', selected_employee) \
                .gte('date', start_date.isoformat()) \
                .lte('date', end_date.isoformat()) \
                .execute()
            
            employee_attendance = employee_attendance_result.data if hasattr(employee_attendance_result, 'data') else []
            
            if employee_attendance:
                df = pd.DataFrame(employee_attendance)
                st.dataframe(
                    df[['date', 'punch_in', 'punch_out', 'status', 'location']],
                    use_container_width=True,
                    column_config={
                        "date": "Date",
                        "punch_in": "Punch In",
                        "punch_out": "Punch Out",
                        "status": "Status",
                        "location": "Location"
                    }
                )
            else:
                st.info("No attendance records found for the selected period.")

# Enhanced JavaScript for geolocation (FREE - uses browser API)
# Note: Streamlit doesn't have direct JavaScript-Python communication
# So we'll primarily use IP-based location with browser geolocation as enhancement
st.markdown("""
<script>
// Enhanced geolocation with error handling
(function() {
    function getLocation() {
        if (navigator.geolocation) {
            const options = {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 60000
            };
            
            navigator.geolocation.getCurrentPosition(
                function(position) {
                    const location = {
                        'latitude': position.coords.latitude,
                        'longitude': position.coords.longitude,
                        'accuracy': position.coords.accuracy,
                        'timestamp': new Date().toISOString()
                    };
                    
                    // Store in sessionStorage (for potential future use)
                    sessionStorage.setItem('user_location', JSON.stringify(location));
                    sessionStorage.setItem('location_timestamp', Date.now().toString());
                    
                    console.log('GPS Location captured:', location);
                },
                function(error) {
                    console.log("Geolocation not available, will use IP-based location");
                    sessionStorage.removeItem('user_location');
                },
                options
            );
        }
    }
    
    // Try to get location on page load (non-blocking)
    setTimeout(getLocation, 500);
})();
</script>
""", unsafe_allow_html=True)

if __name__ == "__main__":
    show()
