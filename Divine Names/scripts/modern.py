"""Popular Indian baby names of about 2005-2025 (names often given in India and by Indian families in
the UK, Canada and the US). The Sanskrit source of each is found by rev.find; the notes below are
for names that are not Sanskrit dictionary words, so that the finder says so plainly instead of
repeating meanings that name websites invent.
"""
BOYS = """Aarav Vihaan Vivaan Ayaan Reyansh Arjun Sai Krishna Ishaan Shaurya Atharv Advik Pranav Advait Dhruv
Kabir Rudra Arnav Aditya Ayush Aryan Yash Rohan Rahul Kian Kiaan Darsh Laksh Krish Shivansh Ansh Ved Vedant
Rishi Ritvik Rithvik Yuvan Yuvraj Neel Om Parth Tanish Tanay Shlok Aadi Avyaan Ahaan Aarush Ayansh Viraj Dev
Hriday Ishan Jai Kavish Mihir Nirav Ojas Pranay Raghav Samar Siddharth Tejas Utkarsh Vansh Viaan Arush
Aniket Aniruddh Abhinav Akshat Anay Arin Darshan Divit Eshaan Gautam Harsh Jatin Karan Kartik Krishiv Lakshya
Manan Nakul Rachit Ronit Sahil Sarthak Shivam Shreyas Tushar Udit Varun Yug Aarush Agastya Akshar Amogh Anirudh
Atul Avinash Chaitanya Daksh Devansh Dhairya Ekansh Garv Hridaan Hrishikesh Ishant Jivan Kanav Keshav Lakshit
Madhav Mayank Mohit Naman Nikhil Nishant Prakhar Pratham Purab Rachit Rajat Reyaan Rian Rishabh Rohit Sameer
Sanjay Saransh Satvik Shaan Sharad Shashwat Shubh Soham Sparsh Sumit Tanmay Tejas Uday Vaibhav Vedansh
Vinay Virat Vishal Vivek Yashas Yatharth Yuvraj Arnav Aayush Ayaansh Shriyan Shreyansh Vihan Advay Aahan""".split()
GIRLS = """Aadhya Ananya Diya Saanvi Pari Myra Anvi Avni Kiara Navya Ira Prisha Riya Siya Tanvi Aarohi Anika
Ishita Kavya Mahi Nitya Aanya Aaradhya Advika Amaira Anaya Anushka Avantika Bhavya Charvi Dhriti Gauri Hiya
Ishani Jiya Khushi Kriti Meera Mira Nysa Pihu Prachi Riddhi Siddhi Samaira Sara Shanaya Shreya Sia Suhani
Tara Trisha Vanya Vedika Yashvi Aditi Ahana Akshara Alisha Amaya Ananya Anika Anvita Arya Avika Bhumi Chhavi
Damini Deepika Devika Divya Esha Gargi Gayatri Harini Ira Isha Ishika Jahnavi Janvi Kashvi Kavya Keya Kirti
Lavanya Mahika Mansi Meher Mishka Mitali Naina Nandini Navya Neha Nidhi Niharika Nisha Pallavi Pooja Prerna
Priya Radhika Rashi Ria Ritika Ruhi Saachi Sakshi Sanvi Sanya Shivani Shruti Simran Sneha Sonal Tanya
Tvisha Urvi Vaidehi Vani Vidhi Vrinda Yamini Zoya Aarna Inaya Kiyara Myra Navika Pihu Rhea Saisha Tara""".split()

# names that are not Sanskrit dictionary words, or whose usual "meaning" is not in the dictionaries
NOTES = {
    "Aarav": ("ārava", "Sanskrit ārava means 'sound, cry' (Monier-Williams). The meaning 'peaceful' often given online is not found in Sanskrit dictionaries."),
    "Reyansh": ("", "Modern name, not a Sanskrit word. Usually explained as 'ray of light' or 'part of Viṣṇu'; neither is supported by dictionaries."),
    "Ayansh": ("", "Modern name, not a Sanskrit word; meanings given online ('ray of light') are not verified."),
    "Advik": ("", "Modern name, not a Sanskrit word ('unique' is the meaning given online; not verified)."),
    "Kiaan": ("", "Modern name, not a Sanskrit word; also an Irish/Persian name (Kian). 'Grace of God' given online is not verified."),
    "Kian": ("", "Irish/Persian name also used by Indian families; not a Sanskrit word."),
    "Myra": ("", "Western name (also read as Hindi 'Mira'); not a Sanskrit word."),
    "Saanvi": ("", "Modern name, not a Sanskrit dictionary word; often said to mean Lakṣmī (not verified)."),
    "Sanvi": ("", "Modern name, not a Sanskrit dictionary word; often said to mean Lakṣmī (not verified)."),
    "Samaira": ("", "Modern name; not a Sanskrit word (similar to Arabic Samira 'companion in evening talk')."),
    "Shanaya": ("", "Modern name; not a Sanskrit word."),
    "Siya": ("sītā", "Hindi/Awadhi form of Sītā (as in 'Siyā-Rām')."),
    "Sia": ("sītā", "Short form of Siyā = Sītā; also a Western name."),
    "Jiya": ("", "Hindi jiyā 'heart, life' (Hindi word, not Sanskrit)."),
    "Pihu": ("", "Hindi word for the call of the peacock / pied cuckoo (Hindi, not Sanskrit)."),
    "Khushi": ("", "Hindi-Urdu khushī 'happiness', from Persian; used by all communities."),
    "Ayaan": ("", "Arabic/Persian origin (ʿayān 'clear, evident' / Persian 'gift of God' as given online); used by Muslim and Hindu families."),
    "Inaya": ("", "Arabic ʿināya 'care, concern'; used by Muslim families."),
    "Zoya": ("", "Persian/Arabic and Greek (Zoe 'life'); used by Muslim families."),
    "Meher": ("", "Persian mehr 'love, kindness, sun'; used by Parsi, Sikh, Muslim and Hindu families."),
    "Kiara": ("", "Western/Italian name used by Indian families; not a Sanskrit word."),
    "Kiyara": ("", "Variant of Kiara; not a Sanskrit word."),
    "Rhea": ("", "Greek name (also read as Hindi Riya); not a Sanskrit word in this spelling."),
    "Vihaan": ("vihāna", "Sanskrit vihāna (Monier-Williams); usually explained as 'dawn, morning'."),
    "Vihan": ("vihāna", "Spelling of Vihaan."),
    "Viaan": ("", "Modern name; not a Sanskrit word ('full of life' given online is not verified)."),
    "Vivaan": ("", "Modern name; not found in Sanskrit dictionaries as a name word ('full of life' given online is not verified)."),
    "Avyaan": ("", "Modern name; not a Sanskrit word."),
    "Reyaan": ("", "Modern name; not a Sanskrit word."),
    "Rian": ("", "Modern / Irish name; not a Sanskrit word."),
    "Saisha": ("", "Modern name; not a Sanskrit word."),
    "Nysa": ("", "Modern / Greek name; not a Sanskrit word."),
    "Mishka": ("", "Modern / Russian name used in India; not a Sanskrit word."),
    "Kashvi": ("", "Modern name; not a Sanskrit dictionary word."),
    "Tvisha": ("tviṣ", "From Sanskrit tviṣ 'light, brightness' (modern name form)."),
    "Purab": ("pūrva", "Hindi pūrab 'east', from Sanskrit pūrva."),
    "Shriyan": ("", "Modern name; not a Sanskrit dictionary word."),
    "Shreyansh": ("śreyāṃsa", "Sanskrit Śreyāṃsa, the 11th Jaina Tīrthaṅkara; modern spelling Shreyansh."),
}
