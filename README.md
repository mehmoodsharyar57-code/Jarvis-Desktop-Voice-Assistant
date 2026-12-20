# Jarvis Desktop Voice Assistant🔥

<img src="https://giffiles.alphacoders.com/212/212508.gif" alt="">

**Have you ever wondered how cool it would be to have your own assistant? Imagine how easier it would be doing Wikipedia searches without opening web browsers, and performing many other daily tasks like playing music with the help of a single voice command, opening different browsers in just a voice command.**

**This project is simple desktop voice assistant built with python named as “Jarvis Desktop Voice Assistant”. This project is fully completed and error free. It was compiled in VS Code Editor.**

**🔸 Let's be honest, it's not as intelligent as in the movie, but it can do a lot of cool things and automate your daily tasks you do on your personal computers/laptops.**

## 📌Built with

<code><img height="30" src="https://raw.githubusercontent.com/github/explore/80688e429a7d4ef2fca1e82350fe8e3517d3494d/topics/python/python.png"></code>

## 📌 Features

Jarvis is now more powerful and bilingual! Some of its key features include:

- **Bilingual Support (FR/EN)**: Native ability to understand and respond in both French and English.
- **Cross-Platform**: Fully compatible with Linux (Fedora, Ubuntu/Debian) and Windows.
- **Greet User**: Greets you based on the time of day.
- **Time & Date**: Tells you the current time and date in the chosen language.
- **System Control**: Restart or Shut down your system via voice commands.
- **Web Browsing**: Open YouTube, Google, or any website.
- **Wikipedia**: Search for information and get a voice summary.
- **Entertainment**: Play music from your local library or tell jokes.
- **Productivity**: Take screenshots and save notes.

## 📌 Key Advantages

Why choose this version of Jarvis?

1.  **Seamless Bilingualism**: No need to manually switch languages. Jarvis detects the intent and adapts its voice and vocabulary dynamically.
2.  **Linux Ready**: Optimized for modern Linux environments using `systemctl` for power management and `xdg-open` for media.
3.  **Modular Architecture**: Built with a centralized translation system (`STRINGS` dictionary), making it extremely easy to add new languages or modify existing ones.
4.  **Zero-Latency Logic**: Optimized command handling replacing complex decision trees with a lean, mapping-based approach.
5.  **Clean & Maintainable**: Refactored according to NASA-inspired coding standards for maximum reliability.

## Requirements

Python 3.6+

## 📌Installation

1. **Fork The Repository**
   - Click the "Fork" button on the top right corner of the repository page.

2. **Clone The Repository**
   - Clone the forked repository to your local machine:
     ```bash
     git clone <URL>
     cd Jarvis-Desktop-Voice-Assistant
     ```

3.  **Create and Activate a Virtual Environment**
     - Create a virtual environment:
     ```bash
     python -m venv .venv
     ```
   - Activate the virtual environment:
     - For Windows:
       ```bash
       .venv\Scripts\activate
       ```
     - For macOS/Linux:
       ```bash
       source .venv/bin/activate
       ```
   - This activates the virtual environment and should look like `(venv) directory/of/your/project>`

### 4. Install Requirements

- Install all the requirements given in **[requirements.txt](https://github.com/kishanrajput23/Jarvis-Desktop-Voice-Assistant/blob/main/requirements.txt)** by running the command `pip install -r requirements.txt`

### 5. System Prerequisites (Linux Only)

Before running Jarvis on Linux, you need to install some system dependencies:

- **For Ubuntu/Debian:**
  ```bash
  sudo apt-get install -y python3-tk python3-dev scrot
  ```
- **For Fedora:**
  ```bash
  sudo dnf install -y python3-tkinter python3-devel scrot
  ```

### 6. Install PyAudio
   - Follow the instructions given **[here](https://stackoverflow.com/questions/52283840/i-cant-install-pyaudio-on-windows-how-to-solve-error-microsoft-visual-c-14)**

6. **Run the Assistant**
  - Run the main script:
    ```bash
    python jarvis.py
    ```
  - Now Enjoy with your own assistant !!!!

7. **Deactivate the Virtual Environment**
   - After you're done, deactivate the virtual environment:
     ```bash
     deactivate
     ```

## 📌Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 📌Author

👤 **Kishan Kumar Rai**

- Twitter: [@kishan_rajput23](https://twitter.com/kishan_rajput23)
- Github: [@kishanrajput23](https://github.com/kishanrajput23)
- LinkedIn: [@kishan-kumar-rai](https://linkedin.com/in/kishan-kumar-rai-23112000)

## 📌Show your support

Please ⭐️ this repository if this project helped you!

## 📌License

This project is [MIT](https://choosealicense.com/licenses/mit/) licensed.

## 📌Learning Resources to Extend This Project

To build this project further and enhance its capabilities, a strong understanding of the following areas is recommended:

### 🐍 Python Fundamentals
Python is the core language behind this project. A solid grasp of syntax, control flow, functions, and error handling will help you modify and extend the assistant’s functionality.  
👉 [Python Programming Course](https://www.mygreatlearning.com/academy/premium/master-python-programming)

### 🎙️ Voice Processing & NLP
Voice commands are processed using speech and text-based techniques. Understanding Natural Language Processing (NLP) concepts such as tokenization and text analysis can help improve voice interaction.  
👉 [Introduction to NLP](https://www.mygreatlearning.com/academy/learn-for-free/courses/introduction-to-natural-language-processing)

### 🤖 Intelligence & Generative AI
Currently, the assistant follows predefined logic. By integrating Generative AI concepts, it can be enhanced into a conversational assistant capable of generating intelligent responses and performing web-based tasks.  
👉 [Introduction to Generative AI](https://www.mygreatlearning.com/academy/premium/master-generative-ai)

### 👁️ Computer Vision
To make the assistant more advanced, computer vision can be introduced for features like face detection and gesture control. Learning image and video processing fundamentals is a good starting point.  
👉 [Computer Vision Essentials](https://www.mygreatlearning.com/academy/learn-for-free/courses/computer-vision-essentials)

### 📄 Related Reading
For a conceptual overview of building voice assistants in Python, you can refer to this article: [CLICK HERE](https://www.mygreatlearning.com/blog/jarvis-desktop-assistant-python-project/)

---

> *Some learning resources mentioned above are shared as part of an educational collaboration.*


## 59 KING — 15 Additive Feature Services

This branch adds a separate `Jarvis/missing_features.py` service module and command hooks while retaining the existing Jarvis modules and commands.

| Feature | Implemented scope / limitation |
|---|---|
| Smart Memory | Explicit remember, recall and forget commands; local JSON storage |
| Task Scheduler | Local one-shot reminders; saved reminders resume when the app starts |
| Multi-tasking | Bounded background task executor exposed to other services |
| Wake Word Detection | Opt-in microphone listener for the configured wake phrase; requires SpeechRecognition and a working microphone |
| Offline Mode | Local date/time/help and local utilities; this is not an offline large language model |
| Smart Error Detection | Structured local error log for the new services |
| Auto Error Repair | Safe bounded retry and diagnostics only; no automatic destructive repair |
| Voice Authentication | Uses the existing voice-authentication service when its profile is configured |
| Clipboard Manager | Read/write clipboard commands |
| Smart Notifications | Windows toast when the optional notification package is available |
| Plugin Store | Lists local plugin modules; does not install or execute untrusted plugins |
| AI Model Switching | Uses the existing AI Connections settings and persists provider/model selection |
| Screen Recording | Start/stop MP4 capture; requires OpenCV, MSS and NumPy |
| AI File Search | Local text-content search across selected common text formats; not semantic AI search |
| Self-Update System | Checks the latest GitHub release and lists assets; does not silently download or install updates |

Optional dependencies for screen recording and notifications are listed in `requirements-jarvis.txt`. Microphone, notification and screen-capture features depend on Windows permissions and installed devices/packages. Existing functions are not intentionally removed or replaced by this additive branch.


## 59 KING autonomy and PC/browser feature additions

The additive `Jarvis/autonomy_suite.py` module and browser helpers add the following command-driven services. They remain separate from the existing legacy modules.

### Website / background browser
- Open a user-supplied HTTP(S) URL in the headless Playwright browser.
- Fill a selected field, type text, send keyboard shortcuts, read page text, scroll, navigate back/forward, wait, take a full-page screenshot, and close the session.
- Form filling does not submit automatically. A separate explicit submit command asks for confirmation.

### Whole-PC controls
- Type text, send keyboard shortcuts, click and scroll using PyAutoGUI.
- List running processes, read screen text using OCR, open selected Windows Settings pages, and copy/move explicitly selected files.
- PyAutoGUI fail-safe remains enabled. OCR requires the separate Tesseract OCR application as well as the Python wrapper.

### Personalization / local AI
- Save theme, logo path, animation preference and custom appearance values in the user's AppData profile. These are saved preferences; full live restyling of every interface widget is not yet complete.
- Optional offline local chat through a separately installed and running Ollama model; no local LLM is bundled.

### Backup / recovery
- Create ZIP backups with SHA-256 verification, schedule one-shot backups that run while JARVIS is open, and restore a verified archive into a new/empty destination.
- Camera backup captures a still image only after an explicit confirmation.
- Verified restore refuses to overwrite existing destination files. It is not yet a one-click replacement of the running application version.

### Packaging / self-development
- Optional PyInstaller EXE and portable ZIP helper commands require a confirmation prompt.
- Self Development can accept a natural-language feature request, inventory source modules, save the request and ask the connected AI for a Urdu implementation plan. It does not silently rewrite its own source code or install an update without review and approval.
- AI App Builder is currently a planning/scaffolding direction, not a complete visual app-generation studio.

### Example command patterns
- `web open https://example.com`
- `web fill input[name="q"] | search words`
- `web key Enter`, `web read`, `web scroll down`, `web close`
- `pc type Hello`, `pc hotkey ctrl c`, `pc click`, `pc scroll -3`
- `pc processes`, `pc ocr`, `pc settings display`
- `pc copy C:\\source.txt | D:\\backup\\source.txt`
- `offline ai Hello` (requires Ollama running locally)
- `backup folder C:\\Users\\User\\Documents`
- `backup schedule 3600 | C:\\Users\\User\\Documents;C:\\Users\\User\\Pictures`
- `JARVIS add feature add a new calendar integration`

Optional services depend on the installed Windows packages, hardware, permissions and external applications. These additions are not a claim that every feature has been runtime-tested on every Windows PC.
