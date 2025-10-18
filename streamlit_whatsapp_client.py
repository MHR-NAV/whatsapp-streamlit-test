"""
Streamlit app to manage a single WhatsApp session and send a message + image (caption).

Usage:
  streamlit run streamlit_whatsapp_client.py

Assumptions:
  - The backend server (whatsapp multi-client) is reachable at API_BASE (default: http://localhost:3000).
  - Backend endpoints:
    POST /clients/start  -> { owner }
    GET  /clients/{id}/status -> { status, qr, ... }
    POST /clients/{id}/send  -> { phone, message, media }
    POST /clients/{id}/stop  -> stops the client
"""
import streamlit as st
import requests
import base64
import time
from io import BytesIO

st.set_page_config(page_title="WhatsApp: Session & Send", layout="centered")
st.title("📱 WhatsApp Session (send message + image caption)")

# -------- Config ----------
API_BASE = st.sidebar.text_input("Backend API base URL", value="http://localhost:3000")
OWNER_ID = st.sidebar.text_input("Owner ID (identifies this Streamlit user)", value="streamlit_user")
POLL_INTERVAL = st.sidebar.number_input("Status poll interval (s, for manual poll)", value=2, min_value=1, step=1)

# Initialize session state
if "client_id" not in st.session_state:
    st.session_state.client_id = None
if "status" not in st.session_state:
    st.session_state.status = None
if "qr" not in st.session_state:
    st.session_state.qr = None
if "last_status_check" not in st.session_state:
    st.session_state.last_status_check = 0

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Session control")
    if st.session_state.client_id:
        st.info(f"Active clientId: `{st.session_state.client_id}`")
        st.write(f"Status: **{st.session_state.status or 'unknown'}**")
        st.write(f"Last checked: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.session_state.last_status_check/1000)) if st.session_state.last_status_check else 'N/A'}")
    else:
        st.write("No active WhatsApp session. Click **Start Session** to create one on the backend.")

    start_col, refresh_col, stop_col = st.columns(3)

    with start_col:
        if st.button("Start Session"):
            try:
                resp = requests.post(f"{API_BASE.rstrip('/')}/clients/start", json={"owner": OWNER_ID}, timeout=10)
                resp.raise_for_status()
                body = resp.json()
                st.session_state.client_id = body.get("clientId")
                st.session_state.status = body.get("status")
                st.session_state.last_status_check = int(time.time() * 1000)
                st.success(f"Started session: {st.session_state.client_id}")
            except Exception as e:
                st.error(f"Failed to start session: {e}")

    with refresh_col:
        if st.button("Refresh status / QR"):
            if not st.session_state.client_id:
                st.warning("No clientId — start session first.")
            else:
                try:
                    resp = requests.get(f"{API_BASE.rstrip('/')}/clients/{st.session_state.client_id}/status", timeout=10)
                    if resp.status_code == 200:
                        data = resp.json()
                        st.session_state.status = data.get("status")
                        st.session_state.qr = data.get("qr")
                        st.session_state.last_status_check = int(time.time() * 1000)
                        st.success(f"Status: {st.session_state.status}")
                        if st.session_state.qr:
                            st.success("QR updated (scan with WhatsApp mobile app).")
                    else:
                        st.error(f"Status request failed: {resp.status_code} - {resp.text}")
                except Exception as e:
                    st.error(f"Failed to fetch status: {e}")

    with stop_col:
        if st.button("Stop Session"):
            if not st.session_state.client_id:
                st.warning("No clientId to stop.")
            else:
                try:
                    resp = requests.post(f"{API_BASE.rstrip('/')}/clients/{st.session_state.client_id}/stop", timeout=10)
                    if resp.status_code == 200:
                        st.success("Stopped session.")
                        st.session_state.client_id = None
                        st.session_state.status = None
                        st.session_state.qr = None
                        st.session_state.last_status_check = 0
                    else:
                        st.error(f"Stop failed: {resp.status_code} - {resp.text}")
                except Exception as e:
                    st.error(f"Failed to stop session: {e}")

with col2:
    st.subheader("Auto-refresh")
    auto_refresh = st.checkbox("Auto-refresh QR/status every 2s", value=False)
    st.caption("Auto-refresh repeatedly polls status — only use while scanning QR.")

# Display QR if present
st.markdown("---")
st.subheader("QR / Status")
if st.session_state.client_id and st.session_state.qr:
    st.write("Scan this QR with the WhatsApp mobile app (Linked Devices → Link a device).")
    try:
        st.image(st.session_state.qr, caption="Scan QR (expires quickly)", use_column_width=False)
    except Exception:
        # if the stored qr is large, attempt to decode and display
        try:
            # qr is expected to be a data URL (data:image/png;base64,...)
            prefix, b64 = st.session_state.qr.split(",", 1)
            b = base64.b64decode(b64)
            st.image(b, caption="Scan QR (decoded)", use_column_width=False)
        except Exception:
            st.write("Couldn't render QR image.")
elif st.session_state.client_id:
    st.info(f"No QR available. Status: **{st.session_state.status}**")
else:
    st.write("No client started yet.")

# If auto_refresh is enabled, do a simple loop that polls server a few times.
# IMPORTANT: This loop runs only while the page is active and will block UI while running.
if auto_refresh and st.session_state.client_id:
    placeholder = st.empty()
    # Poll for up to 60s or until status becomes ready or qr stops changing to reduce continuous polling
    start_t = time.time()
    prev_qr = st.session_state.qr
    while True:
        try:
            resp = requests.get(f"{API_BASE.rstrip('/')}/clients/{st.session_state.client_id}/status", timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                st.session_state.status = data.get("status")
                st.session_state.qr = data.get("qr")
                st.session_state.last_status_check = int(time.time() * 1000)
                # update UI
                placeholder.markdown(f"Auto-refresh: status **{st.session_state.status}**, last: {time.strftime('%H:%M:%S')}")
                if st.session_state.qr and st.session_state.qr != prev_qr:
                    # redraw QR
                    try:
                        st.image(st.session_state.qr, caption="Scan QR (auto-refresh)", use_column_width=False)
                    except Exception:
                        pass
                    prev_qr = st.session_state.qr
            else:
                placeholder.error(f"Status failed: {resp.status_code}")
        except Exception as e:
            placeholder.error(f"Auto-refresh error: {e}")
        time.sleep(POLL_INTERVAL)
        # stop condition: 60s elapsed or status ready
        if time.time() - start_t > 60 or st.session_state.status in ("ready", "authenticated"):
            placeholder.info("Auto-refresh finished (timeout or ready).")
            break

st.markdown("---")
st.subheader("Send message + image (image will be sent as media, message becomes caption)")

with st.form("send_form"):
    phone = st.text_input("Phone number (E.164, without +, e.g. 919876543210 for India)", value="")
    message = st.text_area("Message (caption)", value="Hello from Streamlit + WhatsApp!")
    uploaded_file = st.file_uploader("Upload image (optional) — will be sent as media with caption", type=["png", "jpg", "jpeg", "gif"])
    send_btn = st.form_submit_button("Send")

if send_btn:
    if not st.session_state.client_id:
        st.error("No active session. Start a session first.")
    elif not phone:
        st.error("Enter phone number.")
    else:
        media_payload = None
        if uploaded_file is not None:
            try:
                file_bytes = uploaded_file.read()
                b64 = base64.b64encode(file_bytes).decode("utf-8")
                media_payload = {
                    "filename": uploaded_file.name,
                    "mime": uploaded_file.type or "application/octet-stream",
                    "base64": b64
                }
            except Exception as e:
                st.error(f"Failed to read uploaded file: {e}")
                media_payload = None

        payload = {
            "phone": phone,
            "message": message or "",
        }
        if media_payload:
            payload["media"] = media_payload

        try:
            st.info("Sending...")
            resp = requests.post(f"{API_BASE.rstrip('/')}/clients/{st.session_state.client_id}/send", json=payload, timeout=60)
            if resp.status_code == 200:
                st.success("Message sent (backend responded OK).")
                try:
                    st.json(resp.json())
                except Exception:
                    st.write(resp.text)
            else:
                st.error(f"Send failed: {resp.status_code} - {resp.text}")
        except Exception as e:
            st.error(f"Error while sending: {e}")

st.markdown("---")
st.subheader("Debug / Quick actions")
if st.button("Show current session info"):
    st.write("client_id:", st.session_state.client_id)
    st.write("status:", st.session_state.status)
    st.write("qr present:", bool(st.session_state.qr))
    st.write("last_status_check:", st.session_state.last_status_check)

st.write("Tip: If Streamlit cannot reach the backend due to CORS, add CORS support to the Node server (see instructions below).")
st.write("Tip: Make sure the backend container is running and accessible from your host (localhost:3000 by default).")
