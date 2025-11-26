
#  FINAL MAIN.PY — 10 DOCTOR AUTO-DETECT + AI HYBRID VERSION


from flask import Flask, request, jsonify
import os, time, datetime, json, re, requests, gspread
from oauth2client.service_account import ServiceAccountCredentials
import openai
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
# Use Gemini API key (was OPENAI_API_KEY)
openai.api_key = os.getenv("GEMINI_API_KEY")
if not openai.api_key:
    print("⚠️ GEMINI_API_KEY is not set. Gemini-based AI features will fallback to error messages.")

# Google Sheets Setup
SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
CREDS = ServiceAccountCredentials.from_json_keyfile_name("google_creds.json", SCOPE)
CLIENT = gspread.authorize(CREDS)

sessions = {}
SESSION_TIMEOUT = 600

def cleanup_sessions():
    now = time.time()
    expired = [k for k,v in sessions.items() if now - v.get("last_active",0) > SESSION_TIMEOUT]
    for k in expired:
        sessions.pop(k, None)

# ============================================================
#                10 DOCTOR FULL CONFIGURATION
# ============================================================

DOCTORS = {
    "dr1": {
        "name": "Dr. A Sharma",
        "hospital": "Sharma Health Clinic",
        "department": "General Medicine",
        "visiting_hours": "10:00 AM – 2:00 PM",
        "slot_capacity": 4,
        "slots": ["10:00 AM","10:15 AM","10:30 AM","10:45 AM","11:00 AM","11:15 AM"],
        "token": os.getenv("DR1_TOKEN"),
        "phone_id": os.getenv("DR1_PHONE"),
        "sheet_id": os.getenv("DR1_SHEET_ID"),
        "greeting": "👋 Welcome to Sharma Health Clinic — Assistant for *Dr. A Sharma*."
    },

    "dr2": {
        "name": "Dr. B Mehta",
        "hospital": "Mehta Heart Care",
        "department": "Cardiology",
        "visiting_hours": "6 PM – 9 PM",
        "slot_capacity": 4,
        "slots": ["06:00 PM","06:20 PM","06:40 PM","07:00 PM","07:20 PM"],
        "token": os.getenv("DR2_TOKEN"),
        "phone_id": os.getenv("DR2_PHONE"),
        "sheet_id": os.getenv("DR2_SHEET_ID"),
        "greeting": "Welcome to Mehta Heart Care — Assistant for *Dr. B Mehta*."
    },

    "dr3": {
        "name": "Dr. C Verma",
        "hospital": "Verma Ortho Clinic",
        "department": "Orthopedics",
        "visiting_hours": "4 PM – 7 PM",
        "slot_capacity": 5,
        "slots": ["04:00 PM","04:20 PM","04:40 PM","05:00 PM","05:20 PM"],
        "token": os.getenv("DR3_TOKEN"),
        "phone_id": os.getenv("DR3_PHONE"),
        "sheet_id": os.getenv("DR3_SHEET_ID"),
        "greeting": "Welcome to Verma Ortho — Assistant for *Dr. C Verma*."
    },

    "dr4": {
        "name": "Dr. D Rao",
        "hospital": "Rao Heart Institute",
        "department": "Cardiology",
        "visiting_hours": "9 AM – 1 PM",
        "slot_capacity": 4,
        "slots": ["09:00 AM","09:20 AM","09:40 AM","10:00 AM","10:20 AM"],
        "token": os.getenv("DR4_TOKEN"),
        "phone_id": os.getenv("DR4_PHONE"),
        "sheet_id": os.getenv("DR4_SHEET_ID"),
        "greeting": "Welcome to Rao Heart Institute — Assistant for *Dr. D Rao*."
    },

    "dr5": {
        "name": "Dr. E Singh",
        "hospital": "Singh Orthocare",
        "department": "Orthopedics",
        "visiting_hours": "2 PM – 5 PM",
        "slot_capacity": 4,
        "slots": ["02:00 PM","02:20 PM","02:40 PM","03:00 PM"],
        "token": os.getenv("DR5_TOKEN"),
        "phone_id": os.getenv("DR5_PHONE"),
        "sheet_id": os.getenv("DR5_SHEET_ID"),
        "greeting": "Welcome to Singh Orthocare — Assistant for *Dr. E Singh*."
    },

    "dr6": {
        "name": "Dr. F Khan",
        "hospital": "Khan Children's Clinic",
        "department": "Pediatrics",
        "visiting_hours": "3 PM – 6 PM",
        "slot_capacity": 4,
        "slots": ["03:00 PM","03:15 PM","03:30 PM","03:45 PM"],
        "token": os.getenv("DR6_TOKEN"),
        "phone_id": os.getenv("DR6_PHONE"),
        "sheet_id": os.getenv("DR6_SHEET_ID"),
        "greeting": "Welcome to Khan Children's Clinic — Assistant for *Dr. F Khan*."
    },

    "dr7": {
        "name": "Dr. G Patel",
        "hospital": "Patel Skin Care",
        "department": "Dermatology",
        "visiting_hours": "11 AM – 2 PM",
        "slot_capacity": 3,
        "slots": ["11:00 AM","11:20 AM","11:40 AM","12:00 PM"],
        "token": os.getenv("DR7_TOKEN"),
        "phone_id": os.getenv("DR7_PHONE"),
        "sheet_id": os.getenv("DR7_SHEET_ID"),
        "greeting": "Welcome to Patel Skin Care — Assistant for *Dr. G Patel*."
    },

    "dr8": {
        "name": "Dr. H Das",
        "hospital": "Das MultiCare",
        "department": "General Medicine",
        "visiting_hours": "5 PM – 8 PM",
        "slot_capacity": 4,
        "slots": ["05:00 PM","05:20 PM","05:40 PM","06:00 PM"],
        "token": os.getenv("DR8_TOKEN"),
        "phone_id": os.getenv("DR8_PHONE"),
        "sheet_id": os.getenv("DR8_SHEET_ID"),
        "greeting": "Welcome to Das MultiCare — Assistant for *Dr. H Das*."
    },

    "dr9": {
        "name": "Dr. I Thomas",
        "hospital": "Thomas ENT Center",
        "department": "ENT",
        "visiting_hours": "8 AM – 11 AM",
        "slot_capacity": 4,
        "slots": ["08:00 AM","08:20 AM","08:40 AM","09:00 AM"],
        "token": os.getenv("DR9_TOKEN"),
        "phone_id": os.getenv("DR9_PHONE"),
        "sheet_id": os.getenv("DR9_SHEET_ID"),
        "greeting": "Welcome to Thomas ENT Center — Assistant for *Dr. I Thomas*."
    },
    "dr10": {
        "name": "Dr. J Kumar",
        "hospital": "Kumar Skin Clinic",
        "department": "Dermatology",
        "visiting_hours": "4 PM – 7 PM",
        "slot_capacity": 4,
        "slots": ["04:00 PM","04:20 PM","04:40 PM","05:00 PM"],
        "token": os.getenv("DR10_TOKEN"),
        "phone_id": os.getenv("DR10_PHONE"),
        "sheet_id": os.getenv("DR10_SHEET_ID"),
        "greeting": "Welcome to Kumar Skin Clinic — Assistant for *Dr. J Kumar*."
    }

}

# Reverse lookup
PHONE_TO_DOCTOR = {doc["phone_id"]: key for key, doc in DOCTORS.items()}

# ============================================================
#                  GOOGLE SHEET FUNCTIONS
# ============================================================

def get_sheet(dkey):
    try:
        return CLIENT.open_by_key(DOCTORS[dkey]["sheet_id"]).sheet1
    except:
        return None

def get_booked(dkey, date_str):
    sheet = get_sheet(dkey)
    data = {}
    if not sheet:
        return data
    rows = sheet.get_all_values()[1:]
    for r in rows:
        if len(r) > 9 and r[9] == date_str and r[8].lower() != "cancelled":
            slot = r[4]
            data[slot] = data.get(slot, 0) + 1
    return data

# ============================================================
#                    WHATSAPP SEND
# ============================================================

def send_from_doctor(dkey, to, text):
    d = DOCTORS[dkey]
    url = f"https://graph.facebook.com/v17.0/{d['phone_id']}/messages"
    headers = {"Authorization": f"Bearer {d['token']}", "Content-Type": "application/json"}

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=data)

# ============================================================
#                    AI UNDERSTANDING
# ============================================================

def ai_understand(text):
    try:
        prompt = f"""
        Detect intent: book, cancel, details, medical or none.
        If medical, include a brief summary of the user's question in 'question'.
        Extract date and time if user mentions.
        Return JSON only, with keys: action, date, time, question.

        Text: \"{text}\"
        """
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content":prompt}],
            max_tokens=150
        )
        match = re.search(r"\{.*\}", resp.choices[0].message["content"], re.DOTALL)
        return json.loads(match.group()) if match else {}
    except:
        return {}


def ai_medical_response(text, user_lang=None):
    """
    Use Gemini/OpenAI API to craft a safe medical response.
    This function provides general medical info, red flags, self-care suggestions, and a clear disclaimer.
    It does NOT provide a definitive diagnosis or prescriptions.
    """
    try:
        # If the user language is unknown, ask the model to detect it and reply in same language.
        system_msg = (
            "You are a helpful and cautious medical assistant. "
            "Provide general medical information based on the user's question. Do NOT provide a medical diagnosis, do not prescribe medication, and always include a clear disclaimer to consult a licensed healthcare professional. "
            "If the user asks about symptoms or condition (e.g., typhoid), include: brief definition, common symptoms, typical test suggestions (not instructions to self-test), general self-care measures, when to seek immediate medical care (red flags), and safe, non-prescription guidance. "
            "If the user mentions emergency signs, advise them to seek emergency services. Reply in the user's language when possible. Keep it concise and understandable."
        )

        user_msg = f"User asks: {text}\n\nProvide the answer in the user's language and include a clear disclaimer."

        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg}
            ],
            max_tokens=500,
            temperature=0.2
        )

        content = resp.choices[0].message["content"].strip()
        return content
    except Exception as e:
        # Fallback message for errors
        return (
            "Sorry, I couldn't generate an answer right now. "
            "Please try again later, or consult a healthcare professional for immediate medical concerns."
        )


def simple_intent_heuristic(text):
    """
    Fallback heuristic to detect intent from simple keywords and common misspellings.
    Returns one of: book, cancel, details, medical, or None.
    """
    if not text:
        return None
    t = text.lower()
    # Quick normalization & common typo corrections
    corrections = {
        'typhod': 'typhoid',
        'typhoid fever': 'typhoid',
        'dengue fever': 'dengue'
    }
    for k, v in corrections.items():
        if k in t:
            t = t.replace(k, v)

    # Booking keywords (avoid matching 'appointment' alone which may mean details)
    if any(w in t for w in ["book","book appointment","book a slot","i want to book","book a","book slot","book an appointment"]):
        return 'book'

    # Cancel keywords
    if any(w in t for w in ["cancel","cancel appointment","remove booking","i want to cancel"]):
        return 'cancel'

    # Details keywords
    if any(w in t for w in ["details","my appointment","show appointment","booking details","appointment details","fetch details","when is my appointment"]):
        return 'details'

    # Medical keywords & common disease names
    medical_keywords = ["typhoid","dengue","malaria","fever","rash","cough","cold","headache","vomit","vomiting","stomach pain","abdomen pain","diarrhea","tb","tuberculosis"]
    if any(w in t for w in medical_keywords):
        return 'medical'

    # If not matched
    return None

# ============================================================
#                          WEBHOOK
# ============================================================

@app.route("/", methods=["POST"])
def webhook():
    data = request.get_json()
    value = data["entry"][0]["changes"][0]["value"]

    if "messages" not in value:
        return jsonify({"status":"ignored"}),200

    msg = value["messages"][0]
    user = msg["from"]
    text = msg.get("text", {}).get("body", "").strip()
    text_low = text.lower()

    incoming_id = value["metadata"]["phone_number_id"]
    dkey = PHONE_TO_DOCTOR.get(incoming_id)

    sessions.setdefault(user, {})["last_active"] = time.time()
    step = sessions[user].get("step","start")

    # ========================================================
    #              WELCOME FLOW — AUTO DOCTOR DETECT
    # ========================================================

    if text_low in ["hi","hello","hey","hii","namaste"]:

        doc = DOCTORS[dkey]

        welcome = (
            f"{doc['greeting']}\n\n"
            f"🧑‍⚕️ *Doctor:* {doc['name']}\n"
            f"🏥 *Hospital:* {doc['hospital']}\n"
            f"🩺 *Department:* {doc['department']}\n"
            f"⏰ *Visiting Hours:* {doc['visiting_hours']}\n\n"
            "✨ *How can I help you today?*\n\n"
            "1️⃣ Book Appointment\n"
            "2️⃣ Cancel Appointment\n"
            "3️⃣ Appointment Details\n"
            "4️⃣ Ask Anything (AI Mode)\n\n"
            "Please type 1, 2, 3 or 4."
        )

        send_from_doctor(dkey, user, welcome)

        sessions[user] = {
            "step": "menu",
            "doctor_key": dkey
        }

        return jsonify({"status":"ok"}),200

    # ========================================================
    #                   MENU OPTIONS
    # ========================================================

    if step == "menu":
        dkey = sessions[user]["doctor_key"]

        if text == "1":
            sessions[user]["step"] = "ask_date"
            send_from_doctor(dkey, user, "Please enter appointment date (YYYY-MM-DD) or type 'today'.")
            return jsonify({"status":"ok"}),200

        if text == "2":
            sessions[user]["step"] = "cancel_name"
            send_from_doctor(dkey, user, "Enter booking name:")
            return jsonify({"status":"ok"}),200

        if text == "3":
            sessions[user]["step"] = "fetch_name"
            send_from_doctor(dkey, user, "Enter your booking name:")
            return jsonify({"status":"ok"}),200

        if text == "4":
            sessions[user]["step"] = "ai_mode"
            send_from_doctor(dkey, user, "💬 AI Mode Activated. Ask medical or general questions — for example: 'What is typhoid? Symptoms? What to do?' (This is educational; contact a clinician for diagnosis.)")
            return jsonify({"status":"ok"}),200

        # Keyword checks (allow typed words like 'book', 'cancel', 'details') before AI fallback
        if text_low in ["book", "book appointment", "book a", "book a slot", "book slot"]:
            sessions[user]["step"] = "ask_date"
            send_from_doctor(dkey,user,"You want to book. Enter date (YYYY-MM-DD):")
            return jsonify({"status":"ok"}),200
        if text_low in ["cancel", "cancel appointment", "i want to cancel"]:
            sessions[user]["step"] = "cancel_name"
            send_from_doctor(dkey,user,"Enter booking name:")
            return jsonify({"status":"ok"}),200
        if text_low in ["details","appointment details","my appointment","fetch details","when is my appointment"]:
            sessions[user]["step"] = "fetch_name"
            send_from_doctor(dkey,user,"Enter booking name to fetch details:")
            return jsonify({"status":"ok"}),200
        if text_low in ["ai","ai mode","ask anything","ask","help"]:
            sessions[user]["step"] = "ai_mode"
            send_from_doctor(dkey,user,"💬 AI Mode Activated. Ask medical or general questions — for example: 'What is typhoid? Symptoms? What to do?' (This is educational; contact a clinician for diagnosis.)")
            return jsonify({"status":"ok"}),200

        # AI fallback
        info = ai_understand(text)
        # If the model doesn't return intent, use heuristic fallback to detect common keywords/typos
        if not info.get("action"):
            h = simple_intent_heuristic(text)
            if h:
                info["action"] = h
                print(f"[heuristic] detected action={h} for text={text}")
        else:
            print(f"[model] detected action={info.get('action')} for text={text}")

        if info.get("action") == "book":
            sessions[user]["step"] = "ask_date"
            send_from_doctor(dkey,user,"You want to book. Enter date (YYYY-MM-DD):")
            return jsonify({"status":"ok"}),200

        if info.get("action") == "cancel":
            sessions[user]["step"] = "cancel_name"
            send_from_doctor(dkey,user,"Enter booking name to cancel:")
            return jsonify({"status":"ok"}),200

        if info.get("action") == "details":
            sessions[user]["step"] = "fetch_name"
            send_from_doctor(dkey,user,"Enter booking name to fetch details:")
            return jsonify({"status":"ok"}),200

        if info.get("action") == "medical":
            # Immediately answer medical queries and end session
            text_corrected = text.lower().replace('typhod','typhoid')
            answer = ai_medical_response(text_corrected)
            send_from_doctor(dkey,user,answer)
            sessions.pop(user,None)
            return jsonify({"status":"ok"}),200

        send_from_doctor(dkey,user,"Type 1, 2, 3 or 4.")
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             BOOKING — DATE
    # ========================================================

    if step == "ask_date":
        dkey = sessions[user]["doctor_key"]

        if text_low == "today":
            date = datetime.datetime.now().strftime("%Y-%m-%d")
        else:
            try:
                date = datetime.datetime.strptime(text,"%Y-%m-%d").strftime("%Y-%m-%d")
            except:
                send_from_doctor(dkey,user,"Invalid date. Use YYYY-MM-DD.")
                return jsonify({"status":"ok"}),200

        sessions[user]["date"] = date

        booked = get_booked(dkey,date)
        doc = DOCTORS[dkey]
        cap = doc["slot_capacity"]

        available = [s for s in doc["slots"] if booked.get(s,0)<cap]

        if not available:
            send_from_doctor(dkey,user,"No slots available on this date.")
            sessions.pop(user,None)
            return jsonify({"status":"ok"}),200

        text_slots = "Available Slots:\n"
        for i,s in enumerate(available,1):
            text_slots += f"{i}. {s}\n"

        send_from_doctor(dkey,user,text_slots+"\nChoose slot number:")

        sessions[user]["step"] = "choose_slot"
        sessions[user]["available_slots"] = available
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             BOOKING — SLOT
    # ========================================================

    if step == "choose_slot":
        dkey = sessions[user]["doctor_key"]

        try:
            slots = sessions[user]["available_slots"]
            slot = slots[int(text)-1]
        except:
            send_from_doctor(dkey,user,"Invalid slot.")
            return jsonify({"status":"ok"}),200

        date = sessions[user]["date"]
        booked = get_booked(dkey,date)
        cap = DOCTORS[dkey]["slot_capacity"]

        if booked.get(slot,0)>=cap:
            send_from_doctor(dkey,user,"Slot became full. Try again.")
            return jsonify({"status":"ok"}),200

        sessions[user]["slot"]=slot
        sessions[user]["step"]="ask_name"
        send_from_doctor(dkey,user,"Enter your full name:")
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             BOOKING — NAME
    # ========================================================

    if step == "ask_name":
        sessions[user]["name"]=text
        sessions[user]["step"]="ask_email"
        dkey=sessions[user]["doctor_key"]
        send_from_doctor(dkey,user,"Enter your email (or type 'no'):")
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             BOOKING — EMAIL
    # ========================================================

    if step == "ask_email":
        dkey = sessions[user]["doctor_key"]
        doc = DOCTORS[dkey]

        sessions[user]["email"]=text
        date=sessions[user]["date"]
        slot=sessions[user]["slot"]

        confirm=(
            f"Confirm booking:\n"
            f"Doctor: {doc['name']}\n"
            f"Date: {date}\n"
            f"Time: {slot}\n"
            f"Name: {sessions[user]['name']}\n"
            f"Email: {text}\n\n"
            "Reply 'yes' to confirm."
        )

        send_from_doctor(dkey,user,confirm)
        sessions[user]["step"]="confirm"
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             BOOKING — CONFIRM
    # ========================================================

    if step == "confirm":
        dkey=sessions[user]["doctor_key"]

        if text_low not in ["yes","y"]:
            send_from_doctor(dkey,user,"Booking cancelled.")
            sessions.pop(user,None)
            return jsonify({"status":"ok"}),200

        doc=DOCTORS[dkey]
        date=sessions[user]["date"]
        slot=sessions[user]["slot"]

        booked=get_booked(dkey,date)
        if booked.get(slot,0)>=doc["slot_capacity"]:
            send_from_doctor(dkey,user,"Slot full. Try another.")
            return jsonify({"status":"ok"}),200

        row=[
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            doc["hospital"],
            doc["department"],
            doc["name"],
            slot,
            sessions[user]["name"],
            sessions[user]["email"],
            user,
            "Confirmed",
            date
        ]

        get_sheet(dkey).append_row(row)

        msg=f"✅ Appointment Confirmed!\n{doc['name']}\nDate: {date}\nTime: {slot}"
        send_from_doctor(dkey,user,msg)

        sessions.pop(user,None)
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             CANCEL FLOW
    # ========================================================

    if step == "cancel_name":
        sessions[user]["cancel_name"]=text
        sessions[user]["step"]="cancel_phone"
        anyk=next(iter(DOCTORS.keys()))
        send_from_doctor(anyk,user,"Enter phone number used for booking:")
        return jsonify({"status":"ok"}),200

    if step == "cancel_phone":
        name=sessions[user]["cancel_name"].lower()
        phone=text.strip()

        for dkey,doc in DOCTORS.items():
            sheet=get_sheet(dkey)
            if not sheet:
                continue

            rows=sheet.get_all_values()[1:]
            for idx,r in enumerate(rows, start=2):
                if len(r)>7 and name==r[5].lower() and phone in r[7]:
                    sheet.update_cell(idx,9,"Cancelled")
                    send_from_doctor(dkey,user,"Appointment Cancelled.")
                    sessions.pop(user,None)
                    return jsonify({"status":"ok"}),200

        send_from_doctor(next(iter(DOCTORS)),user,"No appointment found.")
        sessions.pop(user,None)
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             FETCH DETAILS
    # ========================================================

    if step == "fetch_name":
        sessions[user]["fetch_name"]=text.lower()
        sessions[user]["step"]="fetch_phone"
        anyk=next(iter(DOCTORS.keys()))
        send_from_doctor(anyk,user,"Enter phone number:")
        return jsonify({"status":"ok"}),200

    if step == "fetch_phone":
        name=sessions[user]["fetch_name"]
        phone=text.strip()

        for dkey,doc in DOCTORS.items():
            sheet=get_sheet(dkey)
            if not sheet:
                continue

            rows=sheet.get_all_values()[1:]
            for idx,r in enumerate(rows,start=2):
                if len(r)>7 and name==r[5].lower() and phone in r[7]:
                    msg=(
                        "📋 *Your Appointment Details*\n"
                        f"Doctor: {r[3]}\nHospital: {r[1]}\nDept: {r[2]}\n"
                        f"Date: {r[9]}\nTime: {r[4]}\nStatus: {r[8]}"
                    )
                    send_from_doctor(dkey,user,msg)
                    sessions.pop(user,None)
                    return jsonify({"status":"ok"}),200

        send_from_doctor(next(iter(DOCTORS)),user,"No appointment found.")
        sessions.pop(user,None)
        return jsonify({"status":"ok"}),200

    # ========================================================
    #             AI MODE
    # ========================================================

    if step == "ai_mode":
        dkey = sessions[user]["doctor_key"]
        ai = ai_understand(text)
        if not ai.get("action"):
            ai_h = simple_intent_heuristic(text)
            if ai_h:
                ai["action"] = ai_h
                print(f"[heuristic-AI_MODE] detected action={ai_h} for text={text}")
        else:
            print(f"[model-AI_MODE] detected action={ai.get('action')} for text={text}")

        if ai.get("action") == "book":
            sessions[user]["step"] = "ask_date"
            send_from_doctor(dkey,user,"You want to book.\nEnter date (YYYY-MM-DD):")
            return jsonify({"status":"ok"}),200

        if ai.get("action") == "cancel":
            sessions[user]["step"]="cancel_name"
            send_from_doctor(dkey,user,"Enter booking name:")
            return jsonify({"status":"ok"}),200

        if ai.get("action") == "details":
            sessions[user]["step"]="fetch_name"
            send_from_doctor(dkey,user,"Enter your booking name:")
            return jsonify({"status":"ok"}),200

        if ai.get("action") == "medical":
            # handle medical query: get a helpful, safe reply via Gemini
            # Correct minor typos first
            text_corrected = text.lower().replace('typhod','typhoid')
            answer = ai_medical_response(text_corrected)
            send_from_doctor(dkey,user,answer)
            sessions.pop(user,None)
            return jsonify({"status":"ok"}),200

        send_from_doctor(dkey,user,"I didn’t understand. Ask clearly.")
        return jsonify({"status":"ok"}),200

    return jsonify({"status":"ok"}),200


# ============================================================
#               WEBHOOK VERIFY (META)
# ============================================================

@app.route("/", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403


# ============================================================
#                      RUN APP
# ============================================================

if __name__ == "__main__":
    print("🚀 Multi-Doctor WhatsApp Bot Running")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT",5000)))
