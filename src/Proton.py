import pyttsx3
import speech_recognition as sr
from datetime import date
import time
import webbrowser
import datetime
from pynput.keyboard import Key, Controller
import pyautogui
import sys
import os
import subprocess
import shutil
import math
import random
from os import listdir
from os.path import isfile, join
import wikipedia
import Gesture_Controller
import app
from threading import Thread

today = date.today()
r = sr.Recognizer()
keyboard = Controller()

# Init TTS engine
try:
    engine = pyttsx3.init('sapi5')
except:
    engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)
engine.setProperty('rate', 175)  # Slightly faster speech

file_exp_status = False
files = []
path = ''
is_awake = True  # Bot status


def proton_chat():

    def reply(audio):
        try:
            app.ChatBot.addAppMsg(audio)
        except Exception:
            pass  # Chat window may not be open; voice still works
        print(f'[Proton]: {audio}')
        engine.say(audio)
        engine.runAndWait()

    def wish():
        hour = int(datetime.datetime.now().hour)
        if hour >= 0 and hour < 12:
            reply("Good Morning!")
        elif hour >= 12 and hour < 18:
            reply("Good Afternoon!")
        else:
            reply("Good Evening!")
        reply("I am Proton, your AI assistant. How may I help you?")

    # Set Microphone parameters - calibrate to ambient noise automatically
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=1)
        r.dynamic_energy_threshold = True
        print(f'Mic calibrated. Energy threshold: {r.energy_threshold:.0f}')

    # Audio to String
    def record_audio():
        with sr.Microphone() as source:
            r.pause_threshold = 0.8
            voice_data = ''
            try:
                audio = r.listen(source, timeout=10, phrase_time_limit=6)
                voice_data = r.recognize_google(audio)
                print(f'[You]: {voice_data}')
            except sr.WaitTimeoutError:
                pass
            except sr.RequestError:
                reply('Sorry, my speech service is down. Please check your Internet connection.')
            except sr.UnknownValueError:
                pass
            return voice_data.lower()

    # -----------------------------------------------------------------------
    # HELPER: open a Windows app by name
    # -----------------------------------------------------------------------
    def open_app(name):
        apps = {
            'notepad':       'notepad.exe',
            'calculator':    'calc.exe',
            'paint':         'mspaint.exe',
            'word':          'winword.exe',
            'excel':         'excel.exe',
            'powerpoint':    'powerpnt.exe',
            'cmd':           'cmd.exe',
            'terminal':      'wt.exe',
            'file explorer': 'explorer.exe',
            'explorer':      'explorer.exe',
            'task manager':  'taskmgr.exe',
            'control panel': 'control.exe',
            'settings':      'ms-settings:',
            'chrome':        'chrome.exe',
            'edge':          'msedge.exe',
            'firefox':       'firefox.exe',
            'vlc':           'vlc.exe',
            'spotify':       'spotify.exe',
            'camera':        'microsoft.windows.camera:',
            'snipping tool': 'SnippingTool.exe',
        }
        for key, exe in apps.items():
            if key in name:
                try:
                    if exe.startswith('ms-') or exe.startswith('microsoft.'):
                        os.startfile(exe)
                    else:
                        subprocess.Popen(exe)
                    reply(f'Opening {key}')
                    return True
                except Exception as e:
                    reply(f'Could not open {key}. Make sure it is installed.')
                    return True
        return False

    # -----------------------------------------------------------------------
    # MAIN COMMAND HANDLER
    # -----------------------------------------------------------------------
    def respond(voice_data):
        global file_exp_status, files, is_awake, path
        voice_data = voice_data.replace('proton', '').strip()
        print(f'[Command]: {voice_data}')
        try:
            app.eel.addUserMsg(voice_data)
        except Exception:
            pass  # Chat window may not be open

        # ── WAKE UP ──────────────────────────────────────────────────────────
        if is_awake == False:
            if 'wake up' in voice_data:
                is_awake = True
                wish()
            return

        # ── GREETINGS ────────────────────────────────────────────────────────
        if 'hello' in voice_data or 'hi' in voice_data or 'hey' in voice_data:
            wish()

        elif 'what is your name' in voice_data or 'who are you' in voice_data:
            reply('I am Proton, your AI-powered voice assistant!')

        elif 'how are you' in voice_data:
            reply('I am doing great! Ready to assist you.')

        elif 'thank' in voice_data:
            reply('You are welcome! Is there anything else I can help you with?')

        # ── DATE & TIME ──────────────────────────────────────────────────────
        elif 'date' in voice_data:
            reply('Today is ' + today.strftime("%B %d, %Y"))

        elif 'time' in voice_data:
            now = datetime.datetime.now().strftime("%I:%M %p")
            reply(f'The current time is {now}')

        elif 'day' in voice_data:
            reply(f'Today is {datetime.datetime.now().strftime("%A")}')

        # ── SEARCH & WEB ─────────────────────────────────────────────────────
        elif 'search' in voice_data or 'google' in voice_data:
            query = voice_data.split('search')[-1].split('google')[-1].strip()
            if query:
                reply(f'Searching for {query}')
                webbrowser.open(f'https://google.com/search?q={query}')
            else:
                reply('What should I search for?')

        elif 'youtube' in voice_data:
            query = voice_data.split('youtube')[-1].strip()
            if query:
                reply(f'Playing {query} on YouTube')
                webbrowser.open(f'https://www.youtube.com/results?search_query={query}')
            else:
                reply('Opening YouTube')
                webbrowser.open('https://www.youtube.com')

        elif 'open website' in voice_data or 'go to' in voice_data:
            site = voice_data.split('go to')[-1].split('open website')[-1].strip()
            if not site.startswith('http'):
                site = 'https://' + site
            webbrowser.open(site)
            reply(f'Opening {site}')

        elif 'wikipedia' in voice_data:
            query = voice_data.replace('wikipedia', '').strip()
            reply(f'Searching Wikipedia for {query}')
            try:
                summary = wikipedia.summary(query, sentences=2)
                reply(summary)
                try:
                    app.ChatBot.addAppMsg(summary)
                except Exception:
                    pass
            except Exception:
                reply('Sorry, I could not find that on Wikipedia.')

        elif 'location' in voice_data or 'map' in voice_data:
            reply('Which place are you looking for?')
            temp_audio = record_audio()
            if temp_audio:
                try:
                    app.eel.addUserMsg(temp_audio)
                except Exception:
                    pass
                reply(f'Locating {temp_audio}')
                webbrowser.open(f'https://google.com/maps/search/{temp_audio}')
            else:
                reply('I did not catch the place name.')

        # ── OPEN APPLICATIONS ────────────────────────────────────────────────
        elif 'open' in voice_data and not file_exp_status:
            if not open_app(voice_data):
                reply('I do not know how to open that application.')

        # ── SYSTEM CONTROLS ──────────────────────────────────────────────────
        elif 'screenshot' in voice_data or 'take a screenshot' in voice_data:
            path_ss = os.path.join(os.path.expanduser('~'), 'Desktop', f'screenshot_{int(time.time())}.png')
            pyautogui.screenshot(path_ss)
            reply(f'Screenshot saved to your Desktop.')

        elif 'volume up' in voice_data or 'increase volume' in voice_data:
            for _ in range(5):
                pyautogui.press('volumeup')
            reply('Volume increased.')

        elif 'volume down' in voice_data or 'decrease volume' in voice_data:
            for _ in range(5):
                pyautogui.press('volumedown')
            reply('Volume decreased.')

        elif 'mute' in voice_data:
            pyautogui.press('volumemute')
            reply('Muted.')

        elif 'unmute' in voice_data:
            pyautogui.press('volumemute')
            reply('Unmuted.')

        elif 'minimize' in voice_data:
            pyautogui.hotkey('win', 'down')
            reply('Window minimized.')

        elif 'maximize' in voice_data:
            pyautogui.hotkey('win', 'up')
            reply('Window maximized.')

        elif 'close window' in voice_data or 'close tab' in voice_data:
            pyautogui.hotkey('alt', 'f4')
            reply('Closing window.')

        elif 'new tab' in voice_data:
            pyautogui.hotkey('ctrl', 't')
            reply('Opened a new tab.')

        elif 'lock' in voice_data and 'computer' in voice_data:
            pyautogui.hotkey('win', 'l')
            reply('Locking your computer.')

        elif 'sleep' in voice_data and 'computer' in voice_data:
            reply('Putting the computer to sleep.')
            os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0')

        elif 'shutdown' in voice_data:
            reply('Shutting down in 10 seconds. Say cancel to stop.')
            temp = record_audio()
            if 'cancel' in temp:
                os.system('shutdown /a')
                reply('Shutdown cancelled.')
            else:
                os.system('shutdown /s /t 10')

        elif 'restart' in voice_data:
            reply('Restarting the computer.')
            os.system('shutdown /r /t 5')

        # ── KEYBOARD SHORTCUTS ───────────────────────────────────────────────
        elif 'copy' in voice_data:
            pyautogui.hotkey('ctrl', 'c')
            reply('Copied.')

        elif 'paste' in voice_data or 'pest' in voice_data:
            pyautogui.hotkey('ctrl', 'v')
            reply('Pasted.')

        elif 'cut' in voice_data:
            pyautogui.hotkey('ctrl', 'x')
            reply('Cut.')

        elif 'undo' in voice_data:
            pyautogui.hotkey('ctrl', 'z')
            reply('Undone.')

        elif 'redo' in voice_data:
            pyautogui.hotkey('ctrl', 'y')
            reply('Redone.')

        elif 'select all' in voice_data:
            pyautogui.hotkey('ctrl', 'a')
            reply('Selected all.')

        elif 'save' in voice_data:
            pyautogui.hotkey('ctrl', 's')
            reply('Saved.')

        elif 'refresh' in voice_data:
            pyautogui.press('f5')
            reply('Refreshed.')

        elif 'switch window' in voice_data or 'alt tab' in voice_data:
            pyautogui.hotkey('alt', 'tab')
            reply('Switching window.')

        # ── TYPE TEXT ────────────────────────────────────────────────────────
        elif 'type' in voice_data:
            text = voice_data.split('type')[-1].strip()
            if text:
                pyautogui.typewrite(text, interval=0.05)
                reply(f'Typed: {text}')

        elif 'press enter' in voice_data:
            pyautogui.press('enter')
            reply('Enter pressed.')

        elif 'press escape' in voice_data or 'press esc' in voice_data:
            pyautogui.press('esc')
            reply('Escape pressed.')

        elif 'press space' in voice_data:
            pyautogui.press('space')
            reply('Space pressed.')

        elif 'press backspace' in voice_data:
            pyautogui.press('backspace')
            reply('Backspace pressed.')

        # ── MOUSE CONTROLS ───────────────────────────────────────────────────
        elif 'click' in voice_data and 'right' in voice_data:
            pyautogui.rightClick()
            reply('Right clicked.')

        elif 'click' in voice_data:
            pyautogui.click()
            reply('Clicked.')

        elif 'double click' in voice_data:
            pyautogui.doubleClick()
            reply('Double clicked.')

        elif 'scroll up' in voice_data:
            pyautogui.scroll(5)
            reply('Scrolled up.')

        elif 'scroll down' in voice_data:
            pyautogui.scroll(-5)
            reply('Scrolled down.')

        # ── MATH ─────────────────────────────────────────────────────────────
        elif 'calculate' in voice_data or 'what is' in voice_data:
            expr = voice_data.replace('calculate', '').replace('what is', '').strip()
            expr = (expr.replace('plus', '+').replace('minus', '-')
                       .replace('times', '*').replace('multiplied by', '*')
                       .replace('divided by', '/').replace('power', '**')
                       .replace('squared', '**2').replace('cubed', '**3'))
            try:
                result = eval(expr, {"__builtins__": {}}, vars(math))
                reply(f'The answer is {result}')
            except:
                reply(f'Sorry, I could not calculate that.')

        elif 'square root' in voice_data:
            try:
                num = float(''.join(filter(lambda c: c.isdigit() or c == '.', voice_data)))
                reply(f'The square root of {num} is {math.sqrt(num):.4f}')
            except:
                reply('Please say a valid number after square root.')

        # ── FUN & MISC ───────────────────────────────────────────────────────
        elif 'joke' in voice_data:
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs!",
                "Why did the computer go to the doctor? It had a virus!",
                "What do you call a sleeping dinosaur? A dino-snore!",
                "Why was the math book sad? It had too many problems!",
                "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
            ]
            reply(random.choice(jokes))

        elif 'flip a coin' in voice_data or 'coin' in voice_data:
            result = random.choice(['Heads', 'Tails'])
            reply(f'It is {result}!')

        elif 'roll a dice' in voice_data or 'roll dice' in voice_data:
            result = random.randint(1, 6)
            reply(f'You rolled a {result}!')

        elif 'motivat' in voice_data or 'inspire' in voice_data:
            quotes = [
                "Believe you can and you're halfway there.",
                "The only way to do great work is to love what you do.",
                "Push yourself, because no one else is going to do it for you.",
                "Great things never come from comfort zones.",
                "Dream it. Wish it. Do it.",
            ]
            reply(random.choice(quotes))

        elif 'your age' in voice_data or 'how old are you' in voice_data:
            reply('I am ageless! I was born from code.')

        # ── GESTURE RECOGNITION ──────────────────────────────────────────────
        elif 'launch gesture' in voice_data or 'start gesture' in voice_data:
            if Gesture_Controller.GestureController.gc_mode:
                reply('Gesture recognition is already active.')
            else:
                gc = Gesture_Controller.GestureController()
                t = Thread(target=gc.start)
                t.start()
                reply('Gesture recognition launched successfully.')

        elif 'stop gesture' in voice_data:
            if Gesture_Controller.GestureController.gc_mode:
                Gesture_Controller.GestureController.gc_mode = 0
                reply('Gesture recognition stopped.')
            else:
                reply('Gesture recognition is already inactive.')

        # ── FILE NAVIGATION ──────────────────────────────────────────────────
        elif 'list files' in voice_data or 'list directory' in voice_data:
            counter = 0
            path = 'C://'
            files = listdir(path)
            filestr = ""
            for f in files:
                counter += 1
                filestr += str(counter) + ':  ' + f + '<br>'
            file_exp_status = True
            reply('Here are the files in your root directory.')
            try:
                app.ChatBot.addAppMsg(filestr)
            except Exception:
                pass

        elif file_exp_status:
            counter = 0
            if 'open' in voice_data:
                try:
                    idx = int(voice_data.split(' ')[-1]) - 1
                    if isfile(join(path, files[idx])):
                        os.startfile(path + files[idx])
                        file_exp_status = False
                    else:
                        path = path + files[idx] + '//'
                        files = listdir(path)
                        filestr = ""
                        for f in files:
                            counter += 1
                            filestr += str(counter) + ':  ' + f + '<br>'
                        reply('Opened folder.')
                        try:
                            app.ChatBot.addAppMsg(filestr)
                        except Exception:
                            pass
                except:
                    reply('You do not have permission to access this folder.')

            elif 'back' in voice_data:
                if path == 'C://':
                    reply('This is the root directory.')
                else:
                    a = path.split('//')[:-2]
                    path = '//'.join(a) + '//'
                    files = listdir(path)
                    filestr = ""
                    for f in files:
                        counter += 1
                        filestr += str(counter) + ':  ' + f + '<br>'
                    reply('Went back.')
                    try:
                        app.ChatBot.addAppMsg(filestr)
                    except Exception:
                        pass

        # ── SLEEP & EXIT ─────────────────────────────────────────────────────
        elif 'sleep' in voice_data or 'go to sleep' in voice_data:
            reply("Going to sleep. Say 'proton wake up' when you need me.")
            is_awake = False

        elif ('bye' in voice_data) or ('goodbye' in voice_data):
            reply("Goodbye! Have a wonderful day!")
            is_awake = False

        elif ('exit' in voice_data) or ('terminate' in voice_data) or ('quit' in voice_data):
            if Gesture_Controller.GestureController.gc_mode:
                Gesture_Controller.GestureController.gc_mode = 0
            reply("Goodbye! Exiting now.")
            app.ChatBot.close()
            sys.exit()

        # ── HELP ─────────────────────────────────────────────────────────────
        elif 'help' in voice_data or 'what can you do' in voice_data:
            help_text = (
                "I can help you with:<br>"
                "• <b>Web</b>: search, youtube, wikipedia, open website, location<br>"
                "• <b>Apps</b>: open notepad, calculator, chrome, etc.<br>"
                "• <b>System</b>: screenshot, volume up/down, mute, minimize, lock computer, shutdown<br>"
                "• <b>Keyboard</b>: copy, paste, cut, undo, redo, save, type [text]<br>"
                "• <b>Mouse</b>: click, double click, right click, scroll up/down<br>"
                "• <b>Math</b>: calculate [expression], square root [number]<br>"
                "• <b>Gesture</b>: launch/stop gesture recognition<br>"
                "• <b>Fun</b>: joke, flip a coin, roll a dice, motivate me<br>"
                "• <b>Info</b>: date, time, day<br>"
                "Just say 'proton' followed by any command!"
            )
            try:
                app.ChatBot.addAppMsg(help_text)
            except Exception:
                pass
            reply("I can do a lot! Say the commands and I will execute them. Available: search, youtube, wikipedia, open notepad/calculator/chrome, screenshot, volume up/down, mute, minimize, copy, paste, type text, click, scroll, calculate, joke, flip a coin, date, time, and more!")

        else:
            # Fallback: try Wikipedia
            try:
                reply(f"Let me look that up for you.")
                summary = wikipedia.summary(voice_data, sentences=1)
                reply(summary)
                try:
                    app.ChatBot.addAppMsg(summary)
                except Exception:
                    pass
            except:
                reply("I am not sure how to help with that. Say 'proton help' to see what I can do.")


    # ------------------Driver Code--------------------

    t1 = Thread(target=app.ChatBot.start)
    t1.start()

    # Wait for ChatBot to start (max 5 seconds — eel/Chrome may not be available)
    wait_start = time.time()
    while not app.ChatBot.started:
        time.sleep(0.5)
        if time.time() - wait_start > 5:
            print('[Proton] Chat window unavailable — running in voice-only mode.')
            break

    wish()
    voice_data = None
    while True:
        if app.ChatBot.isUserInput():
            voice_data = app.ChatBot.popUserInput()
        else:
            voice_data = record_audio()

        # Process any non-empty voice input (no trigger word required)
        if voice_data and voice_data.strip():
            # Strip 'proton' if accidentally said, but don't require it
            try:
                respond(voice_data)
            except SystemExit:
                reply("Exit successful.")
                break
            except Exception as e:
                print(f"Error in respond(): {e}")
                import traceback; traceback.print_exc()
                reply("Something went wrong. Please try again.")

#proton_chat()