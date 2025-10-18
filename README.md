# WhatsApp Streamlit Client

A Streamlit web application that provides a user-friendly interface for managing WhatsApp sessions and sending messages with images through a backend WhatsApp multi-client server.

## Features

- 📱 **Session Management**: Start, monitor, and stop WhatsApp sessions
- 📧 **Message Sending**: Send text messages with optional image attachments
- 🔄 **Real-time Status**: Check connection status and QR code for authentication
- 🖼️ **Image Support**: Upload and send images with captions
- ⚙️ **Configurable**: Adjustable backend API URL and polling intervals

## Prerequisites

Before running this application, make sure you have:

1. **Python 3.7+** installed on your system
2. **WhatsApp Multi-Client Backend Server** running (default: `http://localhost:3000`)
   - The backend should support the following endpoints:
     - `POST /clients/start` - Start a new WhatsApp client session
     - `GET /clients/{id}/status` - Get client status and QR code
     - `POST /clients/{id}/send` - Send messages with optional media
     - `POST /clients/{id}/stop` - Stop a client session

## Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd whatsapp-streamlit-test
   ```

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install streamlit requests
   ```

## Running the Application

1. **Start the backend WhatsApp server** (make sure it's running on `http://localhost:3000` or update the URL in the app)

2. **Run the Streamlit application**:
   ```bash
   streamlit run streamlit_whatsapp_client.py
   ```

3. **Open your web browser** and navigate to the URL displayed in the terminal (typically `http://localhost:8501`)

## How to Use

### 1. Session Management

1. **Configure Settings** (in the sidebar):
   - **Backend API base URL**: Set the URL of your WhatsApp backend server
   - **Owner ID**: Identify your Streamlit session (default: `streamlit_user`)
   - **Poll interval**: Set how often to check status manually

2. **Start a Session**:
   - Click "Start Session" to create a new WhatsApp client on the backend
   - The app will display your client ID and current status

3. **Scan QR Code**:
   - Click "Refresh status / QR" to get the latest QR code
   - Scan the QR code with your WhatsApp mobile app to authenticate
   - Keep refreshing until status shows "ready"

### 2. Sending Messages

Once your session is authenticated and ready:

1. **Enter recipient phone number** (with country code, e.g., `+1234567890`)
2. **Type your message** in the text area
3. **Optional**: Upload an image file (JPG, PNG, GIF)
4. Click "Send Message" to deliver your message

### 3. Session Control

- **Refresh status / QR**: Update connection status and get new QR codes
- **Stop Session**: Terminate the current WhatsApp session

## Configuration Options

The application provides several configuration options in the sidebar:

- **Backend API base URL**: Change if your backend server runs on a different address
- **Owner ID**: Unique identifier for your session (useful for multi-user setups)
- **Status poll interval**: How frequently to check status when using manual polling

## Troubleshooting

### Common Issues:

1. **"Connection refused" errors**:
   - Ensure the backend WhatsApp server is running
   - Verify the API base URL is correct
   - Check if the backend server is accessible from your machine

2. **QR Code not appearing**:
   - Click "Refresh status / QR" button
   - Wait a few seconds and try again
   - Ensure the backend session was started successfully

3. **Messages not sending**:
   - Verify your session status is "ready"
   - Check that the phone number includes the country code
   - Ensure the recipient has WhatsApp installed

4. **Image upload issues**:
   - Make sure the image file is in a supported format (JPG, PNG, GIF)
   - Check file size limitations on your backend server

### Backend Requirements:

Your WhatsApp multi-client backend server must implement these endpoints:

- `POST /clients/start` - Accept `{"owner": "string"}` and return `{"clientId": "string", "status": "string"}`
- `GET /clients/{id}/status` - Return `{"status": "string", "qr": "base64_string"}`
- `POST /clients/{id}/send` - Accept `{"phone": "string", "message": "string", "media": "base64_string"}`
- `POST /clients/{id}/stop` - Stop the specified client session

## Dependencies

- **streamlit**: Web app framework
- **requests**: HTTP client for API communication

## Development

To modify or extend the application:

1. Edit `streamlit_whatsapp_client.py` for main functionality
2. Update `requirements.txt` if adding new dependencies
3. Test changes by running `streamlit run streamlit_whatsapp_client.py`

## License

[Add your license information here]

## Support

[Add support/contact information here]