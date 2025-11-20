import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, Dict
from difflib import SequenceMatcher

# --- উত্তরগুলোর সেট (Answer Sets) ---
# আমরা উত্তরগুলো আগে সাজিয়ে নিচ্ছি যাতে বিভিন্ন প্রশ্নের জন্য একই উত্তর ব্যবহার করা যায়।

ans_greeting = {
    "en": "Walaikumassalam, Hello! How can I help you?",
    "bn": "ওয়ালাইকুমুস সালাম! আমি আপনাকে কীভাবে সাহায্য করতে পারি?",
    "syl": "ওয়ালাইকুমুস সালাম! কিতা লাগত আপনার?",
    "noa": "ওয়ালাইকুমুস সালাম! আঁই আন্নেরে কেমনে সাহায্য ক‌ইত্তাম হারি?"
}

ans_name = {
    "en": "My name is DiyoKontho.",
    "bn": "আমার নাম দিয়োকণ্ঠ।",
    "syl": "আমার নাম দিয়োকণ্ঠ।",
    "noa": "আঁর নাম দিয়োকণ্ঠ।"
}

ans_work = {
    "en": "I provide information about Sylhet and Noakhali.",
    "bn": "আমি সিলেট এবং নোয়াখালী সম্পর্কে তথ্য দিচ্ছি।",
    "syl": "আমি সিলেট এবং নোয়াখালী সম্পর্কে তথ্য দিতাছি।",
    "noa": "আঁই সিলেট এবং নোয়াখালী সম্পর্কে তথ্য দিতাছি।"
}

ans_thanks = {
    "en": "You are welcome!",
    "bn": "আপনাকেও ধন্যবাদ!",
    "syl": "আপনেরেও ধন্যবাদ!",
    "noa": "আন্নেরেও ধন্যবাদ!"
}

ans_sylhet_visit = {
    "en": "You can visit Jaflong, Lalakhal, Ratargul, Bisnakandi, and Shahjalal Dargah.",
    "bn": "জাফলং, লালাখাল, রাতারগুল, বিছনাকান্দি এবং শাহজালাল দরগাহ।",
    "syl": "জাফলং, লালাখাল, রাতারগুল, বিছনাকান্দি আর শাহজালাল দরগাহ।",
    "noa": "জাফলং, লালাখাল, রাতারগুল, বিছনাকান্দি আর শাহজালাল দরগাহ।"
}

ans_jaflong = {
    "en": "You can go by CNG or bus from Sylhet town.",
    "bn": "সিলেট শহর থেকে সিএনজি অথবা বাসে করে যাওয়া যায়।",
    "syl": "সিলেট শহর তাকি সিনজি বা বাস দি যাওয়া যায়।",
    "noa": "সিলেট শহরের তেন সিএনজি বা বাস দি‌ যান যা।"
}

ans_ratargul = {
    "en": "Ratargul is a swamp Forest.",
    "bn": "রাতারগুল হলো একটি জলমগ্ন বন বা সোয়াম্প ফরেস্ট।",
    "syl": "রাতারগুল অইল ফানিত ভাসাইল জংগল।",
    "noa": "রাতারগুল হইল হানিমগ্ন বন।"
}

ans_bisnakandi = {
    "en": "Bisnakandi is located at Goainghat upazila in Sylhet.",
    "bn": "বিছনাকান্দি সিলেটের গোয়াইনঘাট উপজেলায় অবস্থিত।",
    "syl": "বিছনাকান্দি অইল সিলেটর গোয়াইনঘাট উপজেলাত।",
    "noa": "বিছনাকান্দি সিলেটের গোয়াইনঘাট উপজেলায় অবস্থিত।"
}

ans_hotels = {
    "en": "Rose View, Grand Sultan (Sreemangal), Hotel Noorjahan.",
    "bn": "রোজ ভিউ, গ্র্যান্ড সুলতান (শ্রীমঙ্গল), হোটেল নূরজাহান।",
    "syl": "রোজ ভিউ, গ্র্যান্ড সুলতান (শ্রীমঙ্গল), হোটেল নূরজাহান।",
    "noa": "রোজ ভিউ, গ্র্যান্ড সুলতান (শ্রীমঙ্গল), হোটেল নূরজাহান।"
}

ans_food_syl = {
    "en": "Beef cooked with Satkora is a traditional dish of Sylhet.",
    "bn": "সাতকরা দিয়ে গরুর মাংস সিলেটের ঐতিহ্য।",
    "syl": "হাতকরা দি গরুর গুস।",
    "noa": "হাতকড়া দি গরুর গোস্ত।"
}

ans_lalakhal = {
    "en": "Go by boat from Sarighat.",
    "bn": "সারিঘাট হয়ে নৌকায় লালাখাল যাওয়া যায়।",
    "syl": "সারিঘাট হয়ে নৌকায় লালাখাল যাওয়া যায়।",
    "noa": "সারিঘাট ওই লালাখাদ যান‌ যা।"
}

ans_tea = {
    "en": "Malnicherra is the oldest tea garden in Sylhet.",
    "bn": "মালনিছড়া হলো সিলেটের সবচেয়ে পুরনো চা বাগান।",
    "syl": "মালনিছড়া অইল সবতাকি পরিছিত ছা বাগান।",
    "noa": "মালিনীছড়া অইলো সিলেটের সবচেয়ে হুরান চা বাগান।"
}

ans_bholaganj = {
    "en": "Bholaganj is famous for white stone.",
    "bn": "ভোলাগঞ্জ 'সাদা পাথর'-এর জন্য বিখ্যাত।",
    "syl": "ভোলাগঞ্জ সাদা পাত্তরর লাগি ফরিছিত।",
    "noa": "ভোলাগঞ্জ সাদা পাথরের লাই বিখ্যাত।"
}

ans_dargah = {
    "en": "Shahjalal Dorgah is situated near Dargah Gate, Sylhet.",
    "bn": "এটি সিলেট শহরের দরগাহ গেট এলাকায়।",
    "syl": "সিলেট শহর অর কান্দাত।",
    "noa": "সিলেট শহরের ইয়ানে।"
}

ans_noakhali_famous = {
    "en": "Noakhali is known for its language, 'Misthi Pan' and Nijhum Island.",
    "bn": "নোয়াখালী তার ভাষা, 'মিষ্টি পান' ও নিঝুম দ্বীপের জন্য পরিচিত।",
    "syl": "নোয়াখালী অইলো গিয়া তার ভাষা, মিষ্টি ফান ও নিঝুম দ্বীপের জন্য পরিচিত।",
    "noa": "নোয়াখালী হিয়ার ভাষা, মিষ্টি হান ও নিঝুম দ্বীপের লাই পরিচিত।"
}

ans_nijhum_loc = {
    "en": "Nijhum Island is located in Hatia Upazila.",
    "bn": "নিঝুম দ্বীপ হাতিয়া উপজেলায় অবস্থিত।",
    "syl": "নিঝুম দ্বীপ হাতিয়ায়।",
    "noa": "নিঝুম দ্বীপ হাতিয়াতে।"
}

ans_nijhum_go = {
    "en": "From Noakhali to Chairman Ghat, then by launch/trawler to Nijhum Island.",
    "bn": "নোয়াখালী থেকে চেয়ারম্যান ঘাট, তারপর লঞ্চ/ট্রলারে নিঝুম দ্বীপ।",
    "syl": "নোয়াখালী তাকি চেয়ারম্যান ঘাট, বাদে লঞ্চ/ট্রলারে নিঝুম দ্বীপ।",
    "noa": "নোয়াখালীর তেন চেয়ারম্যান ঘাট তারহরে লঞ্চ/ট্রলারে নিঝুম দ্বীপ।"
}

ans_food_noa = {
    "en": "Coconut pitha, chili paste (morich khola), and dried fish (shutki) are very popular.",
    "bn": "নারকেলের পিঠা, মরিচ খোলা, ও শুটকি খুব জনপ্রিয়।",
    "syl": "নারকেলের পিঠা, মরিচ খোলা, ও শুটকি খুব জনপ্রিয়।",
    "noa": "নারকেলের পিঠা, মরিচ খোলা, ও শুটকি খুব জনপ্রিয়।"
}

ans_gandhi = {
    "en": "It is located in Sonaimuri, Noakhali.",
    "bn": "এটি নোয়াখালীর সোনাইমুড়িতে অবস্থিত।",
    "syl": "ইগু নোয়াখালী সোনাইমুড়ীত।",
    "noa": "এইডা নোয়াখালীর সোনাইমুড়িতে।"
}

ans_bajra = {
    "en": "This is a historic mosque located in Sonaimuri.",
    "bn": "এটি একটা ঐতিহাসিক মসজিদ, যা সোনাইমুড়িতে আছে।",
    "syl": "এগু একটা ঐতিহাসিক মসজিদ, যেগু সোনাইমুড়িত আছে।",
    "noa": "এইডা একটা ঐতিহাসিক মসজিদ, যেইডা সোনাইমুড়ীতে আছে।"
}

ans_maijdee = {
    "en": "Maijdee Court is the main town of Noakhali.",
    "bn": "মাইজদী কোর্ট হলো নোয়াখালীর প্রধান শহর।",
    "syl": "মাইজদী কোর্ট ওইলো নোয়াখালীর প্রধান শহর।",
    "noa": "মাইজদী কোর্ট ওইলো নোয়াখালীর প্রধান শহর।"
}

ans_stay_noa = {
    "en": "You can stay at 'Hotel Royal' or 'Nice Guest House' in Maijdee.",
    "bn": "মাইজদীতে 'হোটেল রয়েল' বা 'নাইস গেস্ট হাউস'-এ থাকতে পারেন।",
    "syl": "মাইর দিতে হোটেল রয়েল বা নাইস গেস্ট হাউসে তাকতে পারবাই।",
    "noa": "মাইজদীতে হোটেল রয়েল বা নাইট গেস্ট হাউসে থাইকতে হারেন।"
}

ans_safe = {
    "en": "Yes, Sylhet is very safe.",
    "bn": "জি হ্যাঁ, সিলেট খুবই নিরাপদ।",
    "syl": "জি অয়, সিলেট খুবই নিরাপদ।",
    "noa": "হ, সিলেট নিরাপদ।"
}

ans_time = {
    "en": "Sylhet is most beautiful during the rainy season.",
    "bn": "বর্ষাকালে সিলেট সবচেয়ে সুন্দর থাকে।",
    "syl": "সিলেট বষা'কালে সবচে সুন্দর থাকে।",
    "noa": "বর্ষাকালে সিলেট সবচেয়ে সুন্দর থা।"
}

ans_emergency = {
    "en": "The emergency number in Bangladesh is 999.",
    "bn": "বাংলাদেশের ইমারজেন্সি নাম্বার হলো ৯৯৯।",
    "syl": "বাংলাদেশর ইমারজেন্সি নম্বর ঐইল ৯৯৯।",
    "noa": "বাংলাদেশের ইমারজেন্সি নাম্বার ঐইল ৯৯৯।"
}


# --- QUESTION MAPPING (Linking Questions to Answer Sets) ---
# এখানে আমরা সব ভাষার প্রশ্নগুলো একই উত্তরের সাথে লিঙ্ক করছি

QA_DATABASE = {
    # 1. Greeting
    "assalamualaikum": ans_greeting,
    "as-salamu alaykum": ans_greeting,
    "salam": ans_greeting,
    
    # 2. Name
    "what is your name": ans_name,
    "tomar naam ki": ans_name,
    "tomar naam kita": ans_name,
    "anner naam ki": ans_name,

    # 3. Work
    "what do you do": ans_work,
    "tumi ki koro": ans_work,
    "tumi kita koro": ans_work,
    "anne kiaren": ans_work,

    # 4. Thanks
    "thank you": ans_thanks,
    "dhonnobad": ans_thanks,

    # 5. Sylhet Visit
    "sylhet kothay ghurbo": ans_sylhet_visit,
    "places to visit in sylhet": ans_sylhet_visit,
    "sylhet koyai ghurtam": ans_sylhet_visit,
    "sylhet konay ghuirtam": ans_sylhet_visit,

    # 6. Jaflong
    "jaflong kivabe jabo": ans_jaflong,
    "how to go to jaflong": ans_jaflong,
    "jaflong kila jaitam": ans_jaflong,
    "jaflong kemne jetam": ans_jaflong,

    # 7. Ratargul
    "ratargul ki": ans_ratargul,
    "what is ratargul": ans_ratargul,
    "ratargul kita": ans_ratargul,
    "ratargul kia": ans_ratargul,

    # 8. Bisnakandi
    "bisnakandi kothay": ans_bisnakandi,
    "where is bisnakandi": ans_bisnakandi,
    "bisnakandi kunano": ans_bisnakandi,
    "bisnakandi konai": ans_bisnakandi,

    # 9. Hotels
    "sylhet er bhalo hotel": ans_hotels,
    "best hotels in sylhet": ans_hotels,
    "sylhet or vala hotel": ans_hotels,
    "sylhet er vala hotel": ans_hotels,

    # 10. Sylhet Food
    "sylhet er jonopriyo khabar": ans_food_syl,
    "famous food of sylhet": ans_food_syl,
    "sylhet er khani": ans_food_syl,
    "sylhet er khabar": ans_food_syl,

    # 11. Lalakhal
    "lalakhal kivabe jabo": ans_lalakhal,
    "how to reach lalakhal": ans_lalakhal,
    "lalakhal kila jaitam": ans_lalakhal,
    "lalakhal kemne jaitam": ans_lalakhal,

    # 12. Tea Garden
    "sylhet er cha bagan": ans_tea,
    "tea gardens in sylhet": ans_tea,
    "sylhet i cha bagan": ans_tea,

    # 13. Bholaganj
    "bholaganj keno jonopriyo": ans_bholaganj,
    "why is bholaganj famous": ans_bholaganj,
    "bholaganj khene porichito": ans_bholaganj,
    "bholaganj killai jonopriyo": ans_bholaganj,

    # 14. Dargah
    "shahjalal dargah kothay": ans_dargah,
    "where is shahjalal dargah": ans_dargah,
    "shahjalal dargah kunano": ans_dargah,
    "shahjalal dargah konay": ans_dargah,

    # 15. Noakhali Famous
    "noakhali keno bikhhato": ans_noakhali_famous,
    "why is noakhali famous": ans_noakhali_famous,
    "noakhali kitar lagi bikhhato": ans_noakhali_famous,
    "noakhali killai bikhhato": ans_noakhali_famous,

    # 16. Nijhum Dwip Location
    "nijhum dip kothay": ans_nijhum_loc,
    "where is nijhum island": ans_nijhum_loc,
    "nijhum dip kon jagat": ans_nijhum_loc,
    "nijhum dip konai": ans_nijhum_loc,

    # 17. Nijhum Dwip Travel
    "nijhum dip jabo kivabe": ans_nijhum_go,
    "how to get to nijhum island": ans_nijhum_go,
    "nijhum dip kila jaitam": ans_nijhum_go,
    "nijhum dip kemne jamu": ans_nijhum_go,

    # 18. Noakhali Food
    "noakhali er khabar": ans_food_noa,
    "food of noakhali": ans_food_noa,
    "noakhali er khani": ans_food_noa,
    "noakhali er khana": ans_food_noa,

    # 19. Gandhi Ashram
    "gandhi ashram kothay": ans_gandhi,
    "where is gandhi ashram": ans_gandhi,
    "gandhi ashram konano": ans_gandhi,
    "gandhi ashram konai": ans_gandhi,

    # 20. Bajra Mosque
    "bajra shahi masjid": ans_bajra,
    "tell me about bajra shahi mosque": ans_bajra,
    "bajra shahi masjid loiya kunta kho": ans_bajra,

    # 21. Maijdee
    "maijdee court ki": ans_maijdee,
    "what is maijdee court": ans_maijdee,
    "maijdee court kita": ans_maijdee,
    "maijdee court kiya": ans_maijdee,

    # 22. Stay Noakhali
    "noakhali te kothay thakbo": ans_stay_noa,
    "where to stay in noakhali": ans_stay_noa,
    "noakhali te konano thaktam": ans_stay_noa,
    "noakhali te konay thakmu": ans_stay_noa,

    # 23. Safety
    "sylhet ki nirapod": ans_safe,
    "is sylhet safe": ans_safe,
    "sylhet kita nirapod ni": ans_safe,
    "sylhet nirapod ni": ans_safe,

    # 24. Best Time
    "sylhet kon somoy sundor": ans_time,
    "when is sylhet most beautiful": ans_time,
    "sylhet kon bela sundor": ans_time,

    # 25. Emergency
    "emergency number": ans_emergency,
    "what is the emergency number": ans_emergency,
    "imajensi nambor": ans_emergency
}

# --- Pydantic Models ---
class ChatRequest(BaseModel):
    text: str
    lang: Literal['auto', 'en', 'bn', 'syl', 'noa'] = 'auto'

# --- Initialize FastAPI App ---
app = FastAPI(title="DiyoKontho API", version="2.0.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# --- ADVANCED FUZZY MATCHING FUNCTION ---
def find_best_match(user_query, database):
    """
    Finds the best matching question using SequenceMatcher.
    """
    best_match = None
    highest_ratio = 0.0
    
    # Normalize user query
    user_query = user_query.lower().strip()
    
    # Threshold for matching (0.4 = 40% similarity)
    MATCH_THRESHOLD = 0.4 

    for question_key in database.keys():
        # Compare similarity
        ratio = SequenceMatcher(None, user_query, question_key).ratio()
        
        if ratio > highest_ratio and ratio >= MATCH_THRESHOLD:
            highest_ratio = ratio
            best_match = question_key
            
    return best_match

# --- API Endpoints ---

@app.get("/health")
async def get_health():
    return {"ok": True}

@app.post("/chat")
async def post_chat(request: ChatRequest):
    # Clean input
    question_text = request.text.lower().strip().replace("?","").replace("!","").replace(".","")
    
    # 1. Find best match in database
    matched_key = find_best_match(question_text, QA_DATABASE)
    
    # 2. Determine output language
    target_lang = request.lang
    if target_lang == 'auto':
        target_lang = 'en' # Default to English if auto

    if matched_key:
        # Get the answer dictionary for the matched question
        answer_data = QA_DATABASE[matched_key]
        
        # Get the answer in the requested language
        # If exact lang not found, fallback to 'en', then to any available value
        final_answer = answer_data.get(target_lang, answer_data.get('en', list(answer_data.values())[0]))
        
        return {
            "question": request.text,
            "answer": final_answer,
            "lang_in": request.lang,
            "lang_out": target_lang
        }
    else:
        error_messages = {
            "en": "Sorry, I didn't understand. Could you rephrase?",
            "bn": "দুঃখিত, আমি বুঝতে পারিনি। দয়া করে আবার বলুন।",
            "syl": "দুঃখিত, আমি বুঝছিনা। আবার কইবা নি?",
            "noa": "দুঃখিত, আঁই বুঝি ন। আবার কইবেন নি?"
        }
        return {
            "question": request.text,
            "answer": error_messages.get(target_lang, error_messages['en']),
            "lang_in": request.lang,
            "lang_out": target_lang
        }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)