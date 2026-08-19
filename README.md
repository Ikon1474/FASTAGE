# FASTag Enquiry API

Real-time FASTag vehicle information lookup API. Bypasses Cloudflare + reCAPTCHA v2 Invisible protection using Playwright/CloakBrowser and 2Captcha.

## Setup and Running

All setup requirements, dependency installation, and server executions are handled automatically via the control scripts:

### Linux / macOS
```bash
# To install dependencies and configure the environment:
./run.sh setup

# To start the Flask server:
./run.sh run
```

### Windows
```cmd
# To install dependencies and configure the environment:
run.bat setup

# To start the Flask server:
run.bat run
```

*Note: The scripts will automatically prompt you for your 2Captcha API key on first run if it is not configured in `.env`.*

## API Endpoints

### `GET /api/fastag?vehicle=<VEHICLE_NUMBER>`
Query FASTag information by vehicle registration number.

### `POST /api/fastag`
**Request Body:**
```json
{
  "vehicle_number": "GJ05RU6417"
}
```

### Response Example (Success)
```json
{
  "success": true,
  "vehicle_number": "GJ05RU6417",
  "data": {
    "fastag_active_status": "Active",
    "last_update_time": "",
    "vr_number": "GJ05RU6417",
    "owner_name": "Rameshbhai Dhirubhai Mulani",
    "brand_name": "Maruti",
    "wheel_count": "4",
    "model_name": "Brezza",
    "provider_name": "IndusInd Bank",
    "biller_id": "INDU00000NATR2",
    "npci_bank_id": "607189",
    "vendor_id": "8",
    "min_max_amount": "100 - 7500",
    "fastag_balance": "0.00 ₹",
    "fastag_message": "IMPORTANT : Please maintain usable balance of ₹200 to avoid getting blacklisted",
    "balance_last_update": "",
    "fastag_status": "Active",
    "blacklisted_support_number": "18602108887",
    "bank_down_message": "Seems like IndusInd  Bank server's are not responding. Please check back after sometime",
    "my_fastag_active_status": "Active"
  },
  "raw_data": {
    "Fastag Active Status": "Active",
    "VR Number": "GJ05RU6417",
    "Owner Name": "Rameshbhai Dhirubhai Mulani",
    "Brand Name": "Maruti",
    "Wheel Count": "4",
    "Model Name": "Brezza",
    "Provider Name": "IndusInd Bank",
    "Biller ID": "INDU00000NATR2",
    "NPCI Bank ID": "607189",
    "Vendor ID": "8",
    "Min-Max Amount": "100 - 7500",
    "Fastag Balance": "0.00 ₹",
    "Fastag Meesage": "IMPORTANT : Please maintain usable balance of ₹200 to avoid getting blacklisted",
    "Fastag Status": "Active",
    "Blacklisted Support Number": "18602108887",
    "Bank Down Message": "Seems like IndusInd  Bank server's are not responding. Please check back after sometime",
    "My Fastag Active Status": "Active"
  },
  "query_time_seconds": 17.48
}
```

## Project Structure
```
ANticapcha/
├── server.py   # Consolidated Flask server & Playwright scraper (silent)
├── run.sh      # Linux/macOS setup and execution control script
├── run.bat     # Windows setup and execution control script
├── .env        # Configuration file (created/updated automatically)
└── venv/       # Python virtual environment
```
