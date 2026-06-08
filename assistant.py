from flask import Flask, render_template, request, jsonify
import datetime
import webbrowser
import wikipedia
import requests

app = Flask(__name__)

# Smart Home Automation Variables
light_status = "OFF"

def get_weather(city):
    """Live Weather Integration API"""
    url = f"https://wttr.in/{city}?format=%C+and+%t"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return f"{city} me abhi ka mausam {response.text} hai."
    except Exception:
        pass
    return "Maaf kijiyega, mausam ki jankari nahi mil payi."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_assistant():
    global light_status
    data = request.json
    query = data.get('query', '').lower().strip()
    reply = "Maaf kijiyega, mujhe iske baare me jankari nahi hai. Kya main isko Google par search karu?"

    # 1. Basic Greetings
    if 'hello' in query or 'hi' in query or 'hey' in query:
        reply = "Hello! Main aapka smart web assistant hoon. Kahiye, aaj main aapki kya madad karoon?"

    # 2. Time Command
    elif 'time' in query or 'samay' in query:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        reply = f"Abhi ka samay hai {strTime}"

    # 3. Date Command
    elif 'date' in query or 'aaj ki tarikh' in query:
        today = datetime.date.today().strftime("%B %d, %Y")
        reply = f"Aaj ki date hai {today}"

    # 4. Wikipedia Integration (Smart Check)
    elif 'wikipedia' in query or 'who is' in query or 'what is' in query:
        # Agar user puchta hai 'who is Mahatma Gandhi', to hum use wikipedia par khojenge
        search_query = query.replace("wikipedia", "").replace("who is", "").replace("what is", "").strip()
        try:
            results = wikipedia.summary(search_query, sentences=1)
            reply = f"Wikipedia ke anusar: {results}"
        except Exception:
            # Agar wikipedia par na mile to automatically Google search trigger hoga
            webbrowser.open(f"https://www.google.com/search?q={search_query}")
            reply = f"Mujhe Wikipedia par nahi mila, isliye maine aapke liye Google par '{search_query}' search kar diya hai."

    # 5. YouTube Open/Search
    elif 'open youtube' in query or 'play' in query:
        search_video = query.replace("open youtube", "").replace("play", "").strip()
        if search_video:
            webbrowser.open(f"https://www.youtube.com/results?search_query={search_video}")
            reply = f"Theek hai, main YouTube par {search_video} open kar raha hoon."
        else:
            webbrowser.open("youtube.com")
            reply = "YouTube open ho gaya hai."

    # 6. Google Search (Any General Query)
    elif 'search' in query or 'google' in query:
        search_text = query.replace("search", "").replace("google", "").strip()
        webbrowser.open(f"https://www.google.com/search?q={search_text}")
        reply = f"Maine Google par {search_text} search kar diya hai."

    # 7. Weather Command
    elif 'weather in' in query or 'mausam' in query:
        city = query.replace("weather in", "").replace("mausam", "").strip()
        if not city: 
            city = "Delhi"  # Default city agar user ne naam na liya ho
        reply = get_weather(city)

    # 8. Smart Home Automation - Light ON
    elif 'turn on the light' in query or 'light on' in query:
        if light_status == "ON":
            reply = "Kamre ki lights pehle se hi ON hain."
        else:
            light_status = "ON"
            reply = "Theek hai, maine kamre ki lights ON kar di hain."

    # 9. Smart Home Automation - Light OFF
    elif 'turn off the light' in query or 'light off' in query:
        if light_status == "OFF":
            reply = "Lights pehle se hi band hain."
        else:
            light_status = "OFF"
            reply = "Maine lights band kar di hain."
            
    # 10. Assistant Details
    elif 'who are you' in query or 'tum kaun ho' in query:
        reply = "Main ek Advanced AI Web Voice Assistant hoon, jise aapne banaya hai!"

    return jsonify({"reply": reply})

if __name__ == '__main__':
    app.run(debug=True)

            