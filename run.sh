#!/bin/bash

check_key() {
    local key=""
    if [ -f .env ]; then
        key=$(grep "TWOCAPTCHA_API_KEY" .env | cut -d'=' -f2)
    fi
    if [ -z "$key" ] || [ "$key" == "YOUR_2CAPTCHA_API_KEY_HERE" ]; then
        read -p "Enter your 2Captcha API Key: " user_key
        if [ ! -z "$user_key" ]; then
            if [ -f .env ]; then
                grep -v "TWOCAPTCHA_API_KEY" .env > .env.tmp && mv .env.tmp .env
            fi
            echo "TWOCAPTCHA_API_KEY=$user_key" >> .env
            if ! grep -q "API_PORT" .env; then echo "API_PORT=5000" >> .env; fi
            if ! grep -q "API_HOST" .env; then echo "API_HOST=0.0.0.0" >> .env; fi
            if ! grep -q "HEADLESS" .env; then echo "HEADLESS=true" >> .env; fi
            echo "API key saved to .env"
        else
            echo "Error: TWOCAPTCHA_API_KEY is required."
            exit 1
        fi
    fi
}

if [ "$1" == "setup" ]; then
    check_key
    python3 -m venv venv
    source venv/bin/activate
    pip install cloakbrowser beautifulsoup4 flask requests python-dotenv
    python -m cloakbrowser install
    exit 0
fi

if [ "$1" == "run" ]; then
    check_key
    source venv/bin/activate
    python server.py
    exit 0
fi

echo "Usage:"
echo "  ./run.sh setup    - Install dependencies and setup environment"
echo "  ./run.sh run      - Start the Flask API server"
echo ""
echo "API Call Examples:"
echo "  GET:"
echo "    curl \"http://localhost:5000/api/fastag?vehicle=GJ05RU6417\""
echo "  POST:"
echo "    curl -X POST http://localhost:5000/api/fastag -H \"Content-Type: application/json\" -d '{\"vehicle_number\": \"GJ05RU6417\"}'"
