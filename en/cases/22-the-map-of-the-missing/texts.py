"""Texts of Case 22, read by generate_data.py. They tell the ending: don't open it before you finish.

Everything here is fiction: people, companies, bus lines and deaths were made up.
The city, the streets, the calendar and the sunsets are real.
"""

# (name, type, description, latitude, longitude)
PLACES = [
    ("St. Brendan Hospital", "hospital",
     "Staff entrance on E 3rd St at Hampton St. There is a mural of a whale on the side wall.",
     35.04865, -85.29165),
    ("Earl's Smokehouse", "restaurant",
     "Barbecue place on E 3rd St, just off N Holly St. Closes at 11 PM.",
     35.04285, -85.27735),
    ("Ducky Wash & Dry", "laundromat",
     "24-hour laundromat on E 3rd St at N Holly St. Neon sign in the shape of a duck.",
     35.04275, -85.27680),
    ("Corwin Building", "office building",
     "On Dodson Ave at Sherman St. It was a piano factory until 1987; now it rents out offices, the largest one to a call center.",
     35.05862, -85.25793),
    ("Hotel Marlow", "hotel",
     "Revolving door on E 4th St at Cherry St.",
     35.05256, -85.30837),
    ("Halloran Yards", "private yard",
     "Fenced yard for containers and vehicles, between Broad St, the freeway and the creek. Gate and guard booth on Broad St at W 27th St.",
     35.02560, -85.31735),
    ("June's Kiosk", "coffee",
     "Coffee and newspapers on the sidewalk of Broad St at W 27th St. Closes at 11:15 PM.",
     35.02583, -85.31790),
    ("Boone residence", "residence", "Walter Boone's house. One story, on Shingle Rd, on the mountainside.",
     35.00780, -85.33900),
    ("Rourke & Sewell Hardware", "store", "Store on Brainerd Rd at N Germantown Rd. Closes at 7 PM.",
     35.02430, -85.24660),
    ("Sewell residence", "residence", "Grant Sewell's house. Two stories, on Talley Rd.",
     35.02120, -85.24170),
    ("Cravens parking lot", "trail",
     "Gravel lot where the mountainside trails begin. The gate closes at sunset.",
     35.01395, -85.34190),
    ("Sunset Rock", "viewpoint",
     "A rock that faces west. It is 1.6 miles (2.6 km) on foot from the Cravens parking lot, along the bluff trail.",
     35.00069, -85.35461),
    ("Park station", "ranger station",
     "Where objects found on the trails are handed in. The maintenance pickup is also kept here.",
     35.00930, -85.32960),
    ("Scenic Gas", "gas station", "On Cummings Hwy, at the foot of the mountain. Open until midnight.",
     35.02350, -85.34580),
    ("Broad 23 Gas", "gas station", "On Broad St at W 23rd St. Open 24 hours.",
     35.03050, -85.31515),
    ("Dugan Towing", "towing", "Garage on 4th Ave.", 35.01840, -85.28010),
    ("River City Linen", "industrial laundry", "Delivers bed linen to hotels and to the hospital.",
     35.04420, -85.29930),
    ("Coolidge Park", "park", "Lawn and carousel on the north bank of the river.", 35.06050, -85.30700),
    ("Downtown Library", "library", "On Broad St, downtown.", 35.04560, -85.31062),
    ("Main Street Market", "market", "On Market St at E Main St.", 35.03650, -85.30750),
    ("The Lamplighter", "bar", "On Market St, near the river. Live music from Thursday to Saturday.",
     35.05453, -85.30933),
    ("Bailey Avenue Church", "church", "In Highland Park. The reverend keeps a board with names at the entrance.",
     35.03790, -85.27980),
    ("St. Elmo School", "school", "Public school on St Elmo Ave.", 35.00560, -85.32778),
    ("Rossville Clinic", "clinic", "Urgent care, 24 hours.", 35.01080, -85.28200),
    ("Northshore Gym", "gym", "On N Market St.", 35.06820, -85.30850),
    ("Tiftonia Grocery", "market", "On Cummings Hwy, in Lookout Valley.", 35.02040, -85.36650),
]

# (company, business, where it is, vehicle, description of the vehicle, how the record is kept)
COMPANIES = [
    ("Halloran Yards", "container yard, with its own security", "Halloran Yards", "HY-2",
     "white pickup, amber light bar on the roof",
     "one sheet per night, already printed with the name on the schedule; the guard fills in time and odometer"),
    ("Dugan Towing", "towing", "Dugan Towing", "DT-1",
     "white tow truck, amber light bar on the roof",
     "driver's notebook, with time, odometer and type of job"),
    ("Scenic Parks", "trail maintenance", "Park station", "SP-4",
     "white pickup, amber light bar on the roof",
     "closing form for the parking lots"),
    ("St. Brendan Hospital", "staff van", "St. Brendan Hospital", "SB-1",
     "blue van, with the name of the hospital", "shift spreadsheet"),
    ("River City Linen", "bed linen delivery", "River City Linen", "RL-3",
     "white van, no light on the roof", "delivery log"),
]

# (taken on, person, role, text)
STATEMENTS = [
    ("2024-08-16", "Keisha Tillery", "wife of Marcus Tillery",
     "Marcus has washed hospital sheets for nine years. He gets off at eleven, gets home a little after "
     "midnight, eats standing up, at the sink, and asks me about my class. On Thursday I woke up at three in the "
     "morning and the plate was still covered. He never wore a watch: he said the bus was his watch. On that "
     "lanyard around his neck he always keeps two things together, his ID badge and his bus card. The card ends in "
     "0619, and we got married on a June 19. He showed it to everybody, as if the machine had guessed."),
    ("2024-08-16", "Rosa Delgado", "worked with Marcus in the hospital laundry",
     "We left together on Wednesday, same as always. I have a car, he doesn't. I drove past him at ten past eleven: "
     "he was at the stop, under the whale, swinging his lanyard, and he waved me on, everything was fine. I offered "
     "him a ride a thousand times. He said his place was out of my way, and it was true. I think about that every "
     "day."),
    ("2024-11-04", "Robert Whitfield", "husband of Carol Ann Whitfield",
     "Every Sunday, from spring until it gets cold, Carol goes up to watch the evening come down on that rock that "
     "faces west. I have a bad knee, so I stay. She starts out at four thirty, sits up there until six sharp and is "
     "back at the car by seven, with light to spare. Thirty-one years of teaching: she does everything by the clock. "
     "Yesterday she left at the same time as always. At eight I called the park."),
    ("2024-11-05", "Dana Pruitt", "park ranger",
     "We found her around ten in the morning, below a narrow stretch of the bluff trail, maybe twenty-five feet down. "
     "Wet leaves on the edge and one long boot scrape in the dirt. Only her footprints, and none beside them. She had "
     "no flashlight. Every year somebody gets lost in this same week. I've already asked for a sign: people set their "
     "clocks at home and don't set their hike."),
    ("2025-02-23", "Brianna Cole", "shared an apartment with Hannah Boyd",
     "On Friday, at eleven forty-four at night, she texted me: 'got a ride, wait up for me'. I waited until three. She "
     "didn't say whose ride it was, and I figured it was somebody from the restaurant. Hannah moved here on the first "
     "of October, and the first thing she bought was her bus card, before she even had a pillow. It's still the same "
     "one. She used to say she wasn't from here yet, but the card already was."),
    ("2025-02-24", "Earl Simmons", "owner of the smokehouse where Hannah worked",
     "I close at eleven. Every night I walk my crew out to the sidewalk and I don't lock the door until the last one "
     "is gone. On Friday Hannah crossed over to the stop, the one in front of the neon duck, and the bus came right "
     "away. I saw her get on, I saw her sit by the window. Nobody followed that bus. I would have seen it: the street "
     "was empty."),
    ("2025-03-09", "Megan Ortiz", "found Hannah Boyd",
     "I run up there on Sundays. I stopped to tie my shoe and saw the backpack. It was about fifteen steps from the "
     "road, it wasn't even really on the trail. I remember thinking that whoever left it there didn't feel like "
     "walking much."),
    ("2025-05-18", "Monica Okafor", "sister of Denise Okafor, lives in Nashville",
     "I was doing the dishes, at home, with the clock on the stove right in front of me: ten forty-six at night, "
     "Thursday. The text said: 'Got stranded again. Found a ride, I'll call you tomorrow.' I answered with a heart, "
     "and she never saw the heart. Denise kept count of everything, her money and her time. She even picked her own "
     "bus card: the one that ended in 0707, because that's her birthday."),
    ("2025-05-19", "Tasha Reed", "worked with Denise at the call center",
     "Our shift ends at ten forty-five. That Thursday we went down together and stood talking at the door of the old "
     "piano factory until her bus showed up. It was the last one, and it comes by there before eleven. She got on, I "
     "walked home. The police asked me if she looked scared. She looked sleepy."),
    ("2025-08-22", "Samuel Price", "night doorman at the Hotel Marlow",
     "I did the midnight round for Wednesday the 20th and wrote it in the log: front desk relieved, all in order. "
     "Peter had already been gone about forty minutes. He went past me through the revolving door, wished me a night "
     "with no guests and walked to the stop on the corner, with that book under his arm. That was the last time I saw "
     "Peter. Wednesday the 20th: it's there in my own handwriting."),
    ("2025-08-22", "Ingrid Lindqvist", "daughter of Peter Lindqvist",
     "My father works the front desk from three to eleven, Monday to Friday. He hasn't driven since his eye surgery. "
     "The hotel gives its employees their bus card, and he used to joke that it was the only benefit that was never "
     "late. We have breakfast together every Wednesday, at his place. This Wednesday I knocked and nobody opened. The "
     "bed was made, and the cat was hungry."),
    ("2025-10-04", "Grant Sewell", "business partner of Dennis Rourke",
     "We closed the store at seven, on Saturday. Dennis stayed to count the register, I went straight home and didn't "
     "go out again. It's obviously the same man: the same mountain, the same way of doing it, and he took Dennis's "
     "watch, like he took the others'. I just want this guy caught before the next one."),
    ("2025-10-05", "Kelly Rourke", "daughter of Dennis Rourke",
     "My father slept with his watch on. It was my grandfather's. The bus? He'd had a pickup since he was sixteen, I "
     "don't think he ever set foot on one. The pickup was still at the store, locked. He and Grant had been fighting "
     "over the partnership: by the contract, if one of them dies, the other one keeps the whole store. My father "
     "wanted to undo that. They were going to sign on Monday."),
    ("2025-10-10", "Rev. Amos Tully", "reverend in Highland Park",
     "Everyone who goes missing in this city gets their name on the board at the entrance of my church. There were "
     "sixty-six in eighteen months. I erased sixty, because they came back: an argument, a debt, a hospital, some "
     "shame. The paper only prints the six. When somebody tells you the six are alike, ask them: alike compared to "
     "whom?"),
    ("2025-10-12", "Ray Colley", "phoned the tip line from Knoxville",
     "It was me. All six. I went up there with them and I kept the watches. They're all put away, I just don't "
     "remember where. Go ahead and write down my name, it's with two L's."),
    ("2025-10-13", "Olivia Tran", "called the tip line",
     "It was Halloween night last year, and I was dressed as a bee, which doesn't help. I got off at the end of the "
     "line and there were no more buses. A white pickup pulled over, with a yellow light on the roof. The man said "
     "nobody else comes by at that hour, and that he'd drop me at home. He was polite. It was the politeness that "
     "scared me. I called my sister right in front of him, and he left."),
    ("2025-10-14", "Ben Castellano", "called the tip line",
     "The night before Thanksgiving, last year, me with a pie in my lap. The kiosk was already closed. A guy in a dark "
     "jacket, with something embroidered on the chest, pulled up in his pickup and asked which way I was headed. He "
     "looked at the pie, he looked at me, I'm six foot five, and he said: 'You'll manage on foot.' I did. But then why "
     "did he stop?"),
    ("2025-10-14", "Ruth Ann Mabry", "called the tip line",
     "It was the Sunday we set the clocks forward, this year. I got mixed up with the time, of course, and was left "
     "stranded. The young man in the pickup said: 'Nobody else comes by at this hour, ma'am.' I told him I was waiting "
     "for my son-in-law. I don't have a son-in-law. I'm seventy-one years old and I can still tell a lie."),
    ("2025-10-15", "Priya Raman", "called the tip line",
     "People are speaking ill of a decent man. On June 12 I got stranded, late at night, and a security guard in a "
     "white pickup took me all the way to my door, in Lookout Valley, and waited until I turned the light on. He "
     "wouldn't take any money. If everybody were like that, this would be a different city."),
    ("2025-10-16", "Jerome Fields", "called the tip line",
     "Easter Sunday, me in my suit. I waited alone, with containers stacked up behind me and the freeway humming. A "
     "white pickup went by, turned around and went by again, slowly. It didn't stop. I went home on foot, looking over "
     "my shoulder. The week after that I bought a car."),
    ("2025-10-17", "Kayla Brooks", "called the tip line",
     "It was the night before the Fourth of July, people were already setting off fireworks. He stopped and asked "
     "which way I was going. I said my boyfriend was on his way on his motorcycle, and he wanted to know my "
     "boyfriend's name. Who asks that? I made up a name. He didn't leave: he stayed there with me, engine running, "
     "until I pretended to answer my phone."),
    ("2025-10-18", "Curtis Bell", "called the tip line",
     "I was on the bus with the woman from the call center, the night she disappeared. We got off at the end of the "
     "line, three of us stranded. I live close by and I walked; so did the other fellow. She stayed under the light, "
     "doing something on her phone. When I turned the corner, I heard an engine start. For five months I told myself I "
     "hadn't heard anything."),
    ("2025-10-20", "Gladys Moreau", "neighbor of Walter Boone",
     "He leaves the house while it's still dark and comes back with things in his pockets. And in the small hours, more "
     "than once, I saw headlights on the road: a light-colored pickup, with a yellow light on top, going up slowly. I'm "
     "not saying it's him. I'm saying I haven't slept well since last year."),
    ("2025-10-22", "Madame Celeste", "psychic, called the tip line",
     "I dreamed of still water and of the letter W. The first reading is free for the police."),
    ("2025-10-28", "Victor Halloran", "owner of Halloran Yards",
     "The yard is private property, and our security takes care of it and of everything around it, from the freeway to "
     "the creek. Whatever happens there, my men handle it. It's been that way since my father. The camera at the gate "
     "records over itself every thirty days, so I can't help you with dates. The truck sheets and the fuel receipts for "
     "the last three months I've already sent. Nobody has told me what they're for."),
    ("2025-10-28", "Cal Dugan", "tow truck driver",
     "My truck is white and it has a yellow light, yes. Since June half the city has been giving me dirty looks over "
     "it. I drive at night because at night is when cars break down. It's all in the notebook: time, mileage and job. "
     "You can take the notebook."),
    ("2025-10-29", "Neal Hargrove", "night guard, Halloran Yards",
     "Wednesday to Sunday, from nine thirty at night to six. I look after the gate, the yard and the sidewalk. After "
     "eleven nobody else comes by here, the stop is empty. You asked me about the night of the woman from the call "
     "center, and that one I can answer, because I keep my receipts for taxes. I went out to dinner, which I'm entitled "
     "to, and at eleven fifty-eight I was in Kimball, paying the check. That's twenty-seven miles. The other nights I "
     "don't remember."),
    ("2025-10-29", "Otis Grady", "night guard, Halloran Yards",
     "I do Mondays and Tuesdays. Neal does the rest of the week: he's from Jasper, he likes the night. The truck sheet "
     "comes already printed with the name of whoever is on the schedule, and we just fill in the time and the odometer. "
     "In August I became a grandfather: it's a girl, seven pounds and one ounce. Want to see the picture?"),
    ("2025-10-30", "Walter Boone", "lives on the mountainside",
     "I find things. A glove, a key, a set of dentures once. I've been walking up there at six in the morning with "
     "Biscuit for eleven years, and I hand it all in at the park station, with the day and the time. Two of those "
     "bodies, I'm the one who found them, yes. Who else was going to? The night of the young woman from the smokehouse "
     "I was in Kimball, like every Friday: soup, pecan pie and Patty telling me about her granddaughter. I keep the "
     "receipts in a shoebox. I gave them to the investigator. He looked at the time and smiled."),
    ("2025-10-30", "Leon Tate", "trail maintenance",
     "I close the parking lots when the sun goes down, and the time changes every day. The Sunday the teacher went "
     "missing I got to Cravens at ten past six. It was already dark, and there was only one car, a green Subaru. I left "
     "the notice on the windshield and the gate open, which is what the manual says to do. I should have waited."),
    ("2025-10-31", "June Albright", "owner of the coffee kiosk",
     "I've been selling coffee on that sidewalk since the stop has been there. I close at eleven fifteen, catch the last "
     "bus and go home. What happens after that I don't know, and I didn't see anything. People leave everything behind: "
     "umbrellas, lunch boxes, cards. It goes in a cigar box, in the guard booth. This year, on the first Saturday of "
     "March, my card was down to zero and I was short on money, and I was given one from the box, with a balance on it. "
     "I used it until it ran out. Is that a crime?"),
    ("2025-11-03", "Edna Marsh", "supervisor at the 911 call center",
     "Twenty-nine years answering the phone in this city. You want to know what a neighborhood is like? Look at what it "
     "complains about. One calls over a dog, another one over a gunshot, and where nobody lives it's the alarm that "
     "calls. Every place that people pass through complains about something. The pastor says there are no complaints in "
     "paradise. Well, in twenty-nine years, detective, I have never taken a call from paradise. Think about what that "
     "means. It isn't what the pastor thinks."),
    ("2025-11-05", "Renata Prado", "night coordinator, Scenic City Transit",
     "I came from Belo Horizonte, in Brazil, eleven years ago, and I've coordinated the night since 2021. There are five "
     "lines, and each one has its last trip. The rule is an old one: the last bus leaves on time, with or without "
     "whoever was about to arrive. I've already written three memos asking for five minutes of tolerance. I sent you the "
     "spreadsheet with the last trips of every line, scheduled and actual, and the card taps."),
    ("2025-11-05", "Lorraine Pike", "night bus driver",
     "When the freight train blocks the crossing, I turn off the engine and count cars. The passengers look at their "
     "watches and don't talk to me. I know what they're thinking. I'm thinking it too, and there's nothing I can do."),
    ("2025-11-06", "Patty Rowe", "waitress in Kimball",
     "Walter? Corner stool, every Friday God sends. He gets here around nine thirty, when the room calms down, and he "
     "doesn't get up until I start flipping the chairs. The kitchen closes at eleven, and he pays a few minutes before "
     "that, so I don't have to open the register again. That Friday in February he brought a jar of honey for my "
     "granddaughter, whose birthday is on the 21st. Your colleague said he'd call me at eight and he called at seven, me "
     "still in my shower cap. That's a detective in a hurry for you."),
    ("2025-11-07", "Dr. Helen Zhou", "medical examiner",
     "The causes, in order of date: undetermined, trauma, asphyxia, undetermined, trauma, asphyxia. Don't draw anything "
     "with that. Almost all of them spent days out in the open, and 'undetermined' is the lack of an answer, it isn't an "
     "answer. And take a look at the shoes."),
    ("2025-11-10", "Tess Calloway", "reporter at the Chattanooga Ledger",
     "I published what I had. The map was mine, the six months of work were mine. About the watches, I had one source. "
     "One. I'd rather not talk about it anymore."),
    ("2025-11-12", "Det. Paul Renner", "task force, memo for the press conference",
     "Six bodies, one mountainside. The center of the six points falls less than a hundred meters from the house of "
     "Walter Boone, 63, who lives alone and drives a blue Buick. He found two of the bodies. Five of the six victims "
     "lived within minutes of him. For the night of Hannah Boyd he presented a receipt from Kimball, printed at 10:58 at "
     "night. That is twenty-seven miles, thirty-five minutes on the road: by 11:35 he could already be back, and her "
     "last text is from 11:44. That leaves time to spare. The rest is convincing the prosecutor."),
]

# (date, title, text)
NEWS = [
    ("2024-08-24", "Body found on trail is hospital worker",
     "The body found on Friday morning on a Lookout Mountain trail is that of Marcus Tillery, 34, missing since the "
     "14th. A resident walking his dog made the discovery. Police have not released the cause of death."),
    ("2024-11-06", "Retired teacher dies on the mountain",
     "Carol Ann Whitfield, 58, was found on Tuesday near the bluff trail. Former students left flowers at the Cravens "
     "parking lot. Authorities are investigating the circumstances."),
    ("2025-03-10", "Missing waitress found dead",
     "Hannah Boyd, 27, disappeared on February 21, after work. It is the third death on the mountainside trails in seven "
     "months. Police are asking people not to hike alone."),
    ("2025-05-25", "Fourth body on the mountainside",
     "Denise Okafor, 41, left work on May 15 and never got home. Her family says she took the bus every day. The "
     "sheriff's office would not comment on whether the cases are related."),
    ("2025-06-08", "Four deaths, one mountain",
     "The Ledger put the four bodies on a map, and they fit inside a circle less than two miles across. A person with "
     "access to the reports told the paper that there was asphyxia and that the victims' watches were taken. If that is "
     "true, someone is keeping mementos. The full map is on page A8."),
    ("2025-08-31", "Hotel receptionist is fifth victim",
     "Peter Lindqvist, 52, was found on Saturday by a mountainside resident, the same man who found the first victim. "
     "City hall is discussing closing the trails at night."),
    ("2025-10-03", "Sixth death pushes city to the limit",
     "Dennis Rourke, 47, owner of a hardware store in Brainerd, was found on Thursday. The county has set up a task "
     "force. Police will not comment on what was found with the bodies."),
    ("2025-10-19", "Who is the man with the dog?",
     "He lives alone in the middle of the map and found two of the six bodies. Neighbors say he goes out before dawn. The "
     "Ledger has learned that the task force has already questioned him twice. When contacted, he asked the reporter "
     "whether they had lost a glove."),
]

# (case, item, note)
BELONGINGS = [
    ("V1", "wallet", "ID and 23 dollars"),
    ("V1", "cell phone", "battery dead"),
    ("V1", "lanyard", "with the hospital ID badge"),
    ("V1", "keys", "house"),
    ("V1", "wedding ring", "on his finger"),
    ("V1", "shoes", "clean soles"),
    ("V2", "cell phone", "last photo at 5:38 PM: the sun touching the horizon"),
    ("V2", "wristwatch", "running, showing the right time"),
    ("V2", "bus card", "in her wallet"),
    ("V2", "wallet", "ID and 41 dollars"),
    ("V2", "car key", "Subaru"),
    ("V2", "water bottle", "half full"),
    ("V2", "hiking boots", "mud up to the ankles"),
    ("V3", "backpack", "folded apron and a library book"),
    ("V3", "envelope", "tips, 61 dollars"),
    ("V3", "cell phone", "battery dead"),
    ("V3", "wristwatch", "on her wrist"),
    ("V3", "keys", "apartment"),
    ("V3", "sneakers", "clean soles"),
    ("V4", "purse", "wallet with 18 dollars and a shopping list"),
    ("V4", "cell phone", "cracked screen, battery dead"),
    ("V4", "digital watch", "on her wrist"),
    ("V4", "earrings", "both"),
    ("V4", "shoes", "clean soles"),
    ("V5", "wallet", "ID and 55 dollars"),
    ("V5", "hotel ID badge", "pinned to his jacket"),
    ("V5", "glasses", "in his pocket, unbroken"),
    ("V5", "wristwatch", "on his wrist"),
    ("V5", "paperback", "bookmark on page 212"),
    ("V5", "cell phone", "battery dead"),
    ("V5", "shoes", "clean soles"),
    ("V6", "wallet", "ID and 140 dollars"),
    ("V6", "cell phone", "switched off"),
    ("V6", "pickup key", "the pickup was at the store"),
    ("V6", "work boots", "clean soles"),
]
