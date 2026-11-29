import game
from game import ResultScreen, TextCard, VideoCard
from play import Bubble, Say, Choose, Fade, Delay, WaitRoom, WaitAction, WaitCond

MOM_QS = [("Good morning! Did you sleep well?", "I slept okay, thanks Mom!"), ("Do you want eggs or pancakes?", "Pancakes, please!"),
          ("Are you excited for your first day?", "A little nervous, but excited!"), ("Did you remember your lunch money?", "Yes, I've got it!"),
          ("Do you want me to drive you?", "The bus is fine, thanks!"), ("Are you feeling okay, honey?", "I'm okay, just a bit tired."),
          ("Do you want some juice?", "Yes please, Mom."), ("Did you finish your homework?", "I did, don't worry!"),
          ("Will you make some new friends today?", "I'll try my best!"), ("Do you need anything from the store?", "Nope, I'm all set!"),
          ("Is something bothering you?", "I'm fine, just thinking."), ("Do you want to talk about anything?", "Maybe later, Mom."),
          ("Should I pack you a snack?", "That would be great, thanks!"), ("Are you sure you're okay?", "Yes, I promise."),
          ("I love you, you know that?", "I love you too, Mom!")]
GIRL_QS = [("Hi! Are you new?", "Yeah, I just moved here!"), ("What's your name?", "I'm Zee."), ("Where did you move from?", "Far away, it's a long story."),
           ("Do you like it here?", "It's okay so far."), ("What music do you like?", "A bit of everything!"), ("Do you play any sports?", "Not really."),
           ("Do you have siblings?", "No, just me."), ("What's your favorite food?", "Pizza, probably."), ("Want to join our group chat?", "Sure, that'd be nice!"),
           ("Why are you so quiet?", "I'm just shy."), ("Are you okay? You look tired.", "I'm fine, really."), ("Did you do the homework?", "Most of it."),
           ("Do you like our teacher?", "She seems nice."), ("What are you doing this weekend?", "Nothing much."), ("Do you want to sit with us tomorrow?", "I'd like that."),
           ("Is it true you talk to yourself?", "No! Well... sometimes."), ("Do you want some of my fries?", "Thanks!"), ("Are you even listening?", "Sorry, yes!")]

T1 = ["Go downstairs and eat breakfast", "Go to school", "Make your schedule (guidance room)", "Pick your classes (counselor's desk)",
      "Go to class", "Play the memory test (your desk)", "Go to the lunchroom", "Go to the lunch line", "Sit at a lunch table",
      "Go back to class", "Go home", "Go to your room", "Do your homework", "Go to sleep"]


def fx_reset(s):
    s.clear_fx()
    s.banner, s.banner_timer, s.energy_banner = None, None, False


def new_day(s, n, energy, gloom=None):
    fx_reset(s)
    s.sleeping = False
    s.door_lock = False
    s.energy_drain = 0.0
    s.stats["energy"] = energy
    if gloom is not None:
        s.gloom = gloom
    s.load_room("bedroom", 340, 500)


def sleep_here():
    """wait for the player to get to their bed and press E"""
    yield WaitRoom("bedroom")
    yield WaitAction("bed")


def day1(s):
    s.stats.update(energy=100.0, health=80.0, relationship=60.0, grades=70.0, happiness=60.0)
    s.sleeping = True
    s.load_room("bedroom", 150, 556)
    s.fade = 1.0
    yield Fade(1.0, 0.0, 1.5)
    yield Bubble("Where am I?")
    yield VideoCard("beginning")
    yield Say("Zee", "I can't wake up unless I survive as this girl.")
    yield Bubble("It should be easy!")
    s.sleeping = False
    s.px, s.py = 340.0, 500.0
    s.pulse_on = True
    yield Say("Zee", "What's happening to me?")
    yield Say("Zee", "My heart is beating so fast!")
    s.anx_rate, s.vibe = 6, 2
    s.set_tasks(T1)
    yield WaitRoom("kitchen")
    fx_reset(s)
    yield Say("Mom", "Good morning honey!")
    yield Say("Mom", "I made you breakfast!")
    yield WaitAction("dining")
    r = yield game.QAGame("Breakfast with Mom", "Mom", MOM_QS, 100, 16, "Answer kindly", "Ignore her", "(You're too drained to answer.)")
    s.stat("relationship", -25)
    s.stat("energy", -(100 - r["coins"]) * 0.3)
    s.stat("happiness", -8)
    yield ResultScreen("Breakfast with Mom", [("Questions answered", r["answered"]), ("Questions ignored", r["ignored"]), ("Points earned", r["points"]),
                                              ("Relationship with Mom", "BAD")],
                       "People with GAD can pull away from the people they love because worry drains their energy. Stigma and shame can delay asking for help, which keeps relationships and health struggling.")
    yield Say("Mom", "Have a great day at school honey!")
    s.done_task(T1[0])
    yield WaitAction("bus")
    s.travel_to("hall", 230, 330)
    yield WaitRoom("hall")
    s.done_task(T1[1])
    yield Say("Zee", "This is your first day at school! Go make your school schedule.")
    s.start_pos = (s.px, s.py)
    yield WaitCond(lambda sc: sc.moved_far(50), lambda sc: setattr(sc, "px", sc.px + 60))
    s.fire_whisper(160, 365, "Ew what a weirdo")
    yield WaitCond(lambda sc: sc.hit_flag, lambda sc: setattr(sc, "hit_flag", True))
    s.hit_flag = False
    s.pulse_on, s.slow, s.vibe, s.anx_rate = True, 0.6, 2, 14
    s.anx_texts = ["There are so many people here.", "They're all judging me.", "I can feel them staring at me.", "Everyone heard that.",
                   "Why did he say that?", "I want to disappear."]
    s.popup("I can feel them staring at me.")
    yield WaitRoom("guidance")
    fx_reset(s)
    s.done_task(T1[2])
    yield Say("Counselor", "Hello! And you must be...?")
    pick = yield Choose("You", "How do you answer?", ["I'm Zee.   (-0 energy)", "Hello Miss! It's nice to meet you! I'm Zee.   (-20 energy)"])
    if pick == 1:
        s.stat("energy", -20)
    yield Say("Counselor", "Hello Zee! Nice to meet you!")
    yield Say("Counselor", "Let's make your schedule!")
    yield WaitAction("counsel_desk")
    r = yield game.ClassPicker()
    s.stat("energy", -r["spent"] * 0.4)
    s.stat("happiness", -4 * r["adv"])
    yield ResultScreen("Your schedule", [("Class %d" % (i + 1), "%s" % n) for i, (n, c) in enumerate(r["classes"])] + [("Points spent", "%d / 30" % r["spent"])],
                       "Many students with GAD overload their schedules out of fear of falling behind, then burn out. Worrying about grades can make school feel overwhelming and harder to do well in.")
    s.done_task(T1[3])
    yield WaitRoom("classroom")
    s.done_task(T1[4])
    s.anx_rate, s.vibe, s.pulse_on = 10, 3, True
    s.anx_texts = ["Everyone is looking at me.", "They already hate me.", "I don't belong in this class.", "Don't trip. Don't trip."]
    for txt, (x, y) in (("dork", (305, 276)), ("weirdo", (705, 276)), ("freak", (305, 386)), ("what a loser", (705, 386))):
        s.fire_whisper(x, y, txt)
        yield Delay(1.4)
    yield WaitAction("class_desk")
    fx_reset(s)
    r = yield game.MemoryObjects(popups=2)
    s.stat("energy", -10)
    s.stat("grades", -3 if r["correct"] < 5 else 2)
    yield ResultScreen("Memory test", [("Objects in the right place", "%d / 8" % r["correct"]), ("Pop-ups closed", r["popups"]), ("Time", "%d s" % r["time"])],
                       "Anxious thoughts compete for attention, so people with GAD often have trouble concentrating and remembering. It isn't laziness: the mind is busy worrying.")
    s.done_task(T1[5])
    yield WaitRoom("lunchroom")
    s.done_task(T1[6])
    yield WaitAction("lunch_line")
    r = yield game.FoodPick()
    s.stat("energy", -6)
    yield ResultScreen("Lunch line", [("Result", "You picked it!" if r["win"] else "You couldn't decide in time"), ("Wrong picks", r["wrong"])],
                       "Even small choices can feel huge with GAD. The mind weighs every risk, so deciding takes much longer and feels exhausting.")
    s.done_task(T1[7])
    yield WaitAction("lunch_table")
    yield Say("Zee", "Every table is full of people. I can't sit at any of them...")
    s.mark_tables = 3.5
    yield Delay(3.5)
    pick = yield Choose("Zee", "Where do you want to eat?", ["Eat in the library   (0 energy)", "Eat in the lunchroom   (-10 energy)"])
    if pick == 1:
        s.stat("energy", -10)
        yield Say("Zee", "Okay... that table by the wall looks the least scary.")
    else:
        s.travel_to("library", 140, 540)
        yield WaitRoom("library")
    s.done_task(T1[8])
    kid = s.add_npc("female_student", s.px + 90, s.py + 4, "kid")
    yield Say("Mia", "Hi! Is anyone sitting here?")
    r = yield game.ScrambleGame()
    s.stat("energy", -8)
    s.stat("relationship", 4 * r["correct"] / 4.0)
    yield ResultScreen("Making conversation", [("Sentences finished", "%d / 4" % r["correct"]), ("Ran out of time", r["timeouts"])],
                       "With GAD, nerves can scramble your words, making it hard to start conversations and make friends. Fear of saying the wrong thing can leave people feeling alone.")
    yield Say("Mia", "See ya!")
    s.remove_npc(kid)
    yield WaitRoom("classroom")
    s.done_task(T1[9])
    yield WaitAction("class_desk")
    r = yield game.CheckGame()
    s.stat("energy", -8)
    s.stat("grades", -2)
    yield ResultScreen("Perfect worksheet", [("Answers correct", "%d / 5" % r["correct"]), ("Times you re-checked", r["rechecks"]), ("Time", "%d s" % r["time"])],
                       "Fear of mistakes and perfectionism can make people with GAD re-check everything again and again, using up time and energy and making school harder.")
    yield WaitAction("bus")
    s.travel_to("kitchen", 700, 430)
    yield WaitRoom("kitchen")
    s.done_task(T1[10])
    yield Say("Mom", "How was your day sweetie?")
    pick = yield Choose("You", "What do you do?", ["Talk to her   (-20 energy)", "Don't talk to her   (0 energy)"])
    if pick == 0:
        s.stat("energy", -20)
        s.stat("relationship", 12)
        yield Say("Zee", "It was... a lot. But it was okay, Mom.")
    yield WaitRoom("bedroom")
    s.done_task(T1[11])
    pick = yield Choose("Zee", "It's late. What do you want to do?", ["Do my homework", "Go to sleep"])
    if pick == 1:
        yield game.BedPopups()
    yield WaitAction("desk")
    r = yield game.FocusGame()
    s.stat("grades", -8)
    s.stat("energy", -10)
    yield ResultScreen("Homework", [("Correct answers caught", "%d / %d" % (r["good"], r["total"])), ("Distractions", r["hits"]), ("Score", "LOW")],
                       "People with GAD are often distracted by worries in class and at home, so it's hard to pay attention. Over time that can lead to lower grades, even when they work very hard.")
    s.done_task(T1[12])
    yield WaitAction("bed")
    s.done_task(T1[13])
    yield Fade(0.0, 1.0, 1.0)
    yield TextCard(["12:00 AM", "You finally fall asleep."], 2.5)
