from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)

# 🔧 CONFIGURATION
DIALOGFLOW_PROJECT_ID = "customer-support-qboh"  # e.g. my-bot-1234
SESSION_ID = "12345"  # You can make this unique per call later
LANGUAGE_CODE = "en"  # or "en-IN" for Indian English

# Paste your Google Cloud access token (expires ~1 hr)
ACCESS_TOKEN = "ya29.c.c0ASRK0GYB8L5VsWtFhAVI5sqYQL4VCqUs20OTuwd-HiAPsn302vQGhFzVoiZDhEqV7rRLWL2Ce_ZvhOsAY_xxOGLSBsUJOrRnTAHmp79ZKm1Dvxtrp2YyK7hd6G6bza7u5Csvm--ANIHnsO7nm3BSTZzBYVpI-3YCLS-qeDrbuWNfteQUsjpildqCL6_H3ZPo2VI3y0JtB3njQhT6UKzOf3SgzBq6k4ZnPuqEgfshFEuNY2BcDedzW9gK93VJTRDBRm0sSveUpJ9z66o-IELFMW7N8k9IyMdoaXHfWCtc8E8FIHqBGSovEaE6ndFepF0cAkzZfD7Jq8sA-cJ1gPBM02NBNDIk5wQU3CLqA1ohFQ34sdjGNgwWo0QNlxlnFRouVo3SlwH399AQmQwdpbvu0r7m41ntWv3jw5yXW9a_7305lsRuM3YMhlrcJsUfFt9-zqywS90YhwwdJFbeZixr5hOocZs75WIjr9eXcz0bxoq2bRUdqXJqax-ulh_i-r-_9QcoJhhhwI7OR3qlw19MbU4wO279rejYWvz0wWvsu101rU-dbscMYtgO9S_Zadm-IOf5J5JV9-bwn05Q5iiM5dqbrvzIjO2oyY5YQanpZfFqxfp27XdoiUa40Jextsr4_2Xbf6MUIa4_YrntfImZak5sOOM2Fq6inu6tlt36je8dUUaIQqis5QjcIOeRWBmVbnn9cmvjF4uw-53aXkZ74klnVxW_sI1lm7yZXkuvQ0mSowh0QRVRoq-0hj_BRzQnkkpjiSrbSr7tUgz88VyUm188xrR3rohVwUmRId6x09X3dwM5vw9qkombY5-3fbr2sx9OQkhJnFqjmjtUniuU4X-29xZwS4wItrz9FdtF_6ZecOrjsvJ5JBIIFs997dOhWdX6kdit50eIlS5s-6BmvUz0iRUlyQSj6kxOQ57-ix6xWWhIFuhb2S7qe47yqwUpQcv7YYxYFVvjd_zcsBseIybn4IJIRWy79iOb1OrOyVImBa_Yu45SuZg"


@app.route("/voice", methods=["POST"])
def voice():
    """Handles incoming Twilio voice webhook"""
    user_input = request.form.get("SpeechResult", "")
    print(f"User said: {user_input}")

    # If this is the first call, Twilio won't have speech yet
    if not user_input:
        twiml = """
        <Response>
            <Say voice="Polly.Aditi">Hello! I am your Dialogflow voice assistant. How can I help you today?</Say>
            <Gather input="speech" action="/voice" method="POST" timeout="5"/>
        </Response>
        """
        return Response(twiml, mimetype="text/xml")

    # --- Send user input to Dialogflow ---
    url = f"https://dialogflow.googleapis.com/v2/projects/{DIALOGFLOW_PROJECT_ID}/agent/sessions/{SESSION_ID}:detectIntent"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "queryInput": {
            "text": {
                "text": user_input,
                "languageCode": LANGUAGE_CODE
            }
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        df_data = response.json()

        # Extract Dialogflow’s reply
        reply_text = df_data["queryResult"]["fulfillmentText"]
        print(f"Dialogflow replied: {reply_text}")

        # --- Send spoken response back to Twilio ---
        twiml = f"""
        <Response>
            <Say voice="Polly.Aditi">{reply_text}</Say>
            <Gather input="speech" action="/voice" method="POST" timeout="5"/>
        </Response>
        """

        return Response(twiml, mimetype="text/xml")

    except Exception as e:
        print("Error:", e)
        twiml = """
        <Response>
            <Say>Sorry, something went wrong connecting to Dialogflow.</Say>
        </Response>
        """
        return Response(twiml, mimetype="text/xml")


if __name__ == "__main__":
    # Run locally on port 5000
    app.run(host="0.0.0.0", port=5000)
