#!/usr/bin/env python3

import curses
import textwrap
import os

# --- POSITION MAP FOR VILLAGE ---
VILLAGE_MAP = {
    1: ("Wood Carver", 0, 0),
    2: ("Apothecary", 0, 1),
    3: ("Prostitute", 0, 2),
    4: ("Doctor", 0, 3),
    5: ("Grocer", 0, 4),
    6: ("Well", 1, 0),
    7: ("Military Fort I", 1, 1),
    8: ("Town Hall", 1, 2),
    9: ("Fortune Teller", 1, 3),
    10: ("Veterinarian", 1, 4),
    11: ("Temple A", 2, 0),
    12: ("Cottage I", 2, 1),
    13: ("Village Square", 2, 2),
    14: ("Blacksmith", 2, 3),
    15: ("Garden", 2, 4),
    16: ("Temple B", 3, 0),
    17: ("Cottage II", 3, 1),
    18: ("Pub", 3, 2),
    19: ("Bakery", 3, 3),
    20: ("Military Fort II", 3, 4),
    21: ("Field West", 4, 0),
    22: ("Field East", 4, 1),
    23: ("Cook", 4, 2),
    24: ("Spa", 4, 3),
    25: ("Cottage", 4, 4),
    26: ("House A", 0, 0),
    27: ("House B", 0, 1),
    28: ("House C", 1, 0),
    29: ("House D", 1, 1),
}

LOCATION_TO_POS = {name: (pos, row, col) for pos, (name, row, col) in VILLAGE_MAP.items()}

# --- WORLD DATA (New 25-location village with named NPCs) ---
WORLD = {
    "Wood Carver": {
        "desc": "A workshop filled with wood shavings and intricate carvings.",
        "exits": {"south": "Well", "east": "Apothecary"},
        "npcs": {"Marcus": "A skilled wood carver.", "Elena": "An apprentice wood carver."},
        "items": ["wooden carving"],
    },
    "Apothecary": {
        "desc": "Shelves lined with herbs, potions, and remedies.",
        "exits": {"west": "Wood Carver", "south": "Military Fort I", "east": "Prostitute"},
        "npcs": {"Sage": "An elderly apothecary.", "Lyra": "An herb gatherer."},
        "items": ["healing potion"],
    },
    "Prostitute": {
        "desc": "A comfortable establishment with lavish furnishings.",
        "exits": {"west": "Apothecary", "south": "Town Hall", "east": "Doctor"},
        "npcs": {"Vera": "A charming host.", "Rose": "An entertainer."},
        "items": ["silk scarf"],
    },
    "Doctor": {
        "desc": "A clean medical office with various instruments.",
        "exits": {"west": "Prostitute", "south": "Fortune Teller", "east": "Grocer"},
        "npcs": {"Dr. Aldric": "A skilled doctor."},
        "items": ["medical kit"],
    },
    "Grocer": {
        "desc": "A market stall overflowing with fresh produce.",
        "exits": {"west": "Doctor", "south": "Veterinarian"},
        "npcs": {"Garrett": "A friendly grocer."},
        "items": ["fresh produce"],
    },
    "Well": {
        "desc": "The village well, a central gathering place.",
        "exits": {"north": "Wood Carver", "south": "Temple A", "east": "Military Fort I"},
        "npcs": {"Thomas": "A villager drawing water.", "Sarah": "Another villager."},
        "items": ["wooden bucket"],
    },
    "Military Fort I": {
        "desc": "A fortress with high walls and disciplined guards.",
        "exits": {"west": "Well", "north": "Apothecary", "south": "Cottage I", "east": "Town Hall"},
        "npcs": {"Captain Thorne": "An Empire soldier on patrol.", "Sergeant Kain": "A second soldier."},
        "items": ["iron shield"],
    },
    "Town Hall": {
        "desc": "The administrative heart of the village.",
        "exits": {"west": "Military Fort I", "north": "Prostitute", "south": "Village Square", "east": "Fortune Teller"},
        "npcs": {"Mayor Cedric": "The village leader."},
        "items": ["official seal"],
    },
    "Fortune Teller": {
        "desc": "An incense-filled hut draped in velvet.",
        "exits": {"west": "Town Hall", "north": "Doctor", "south": "Blacksmith", "east": "Veterinarian"},
        "npcs": {"Mystica": "A mysterious fortune teller."},
        "items": ["crystal ball"],
    },
    "Veterinarian": {
        "desc": "An office caring for animals.",
        "exits": {"west": "Fortune Teller", "north": "Grocer", "south": "Garden"},
        "npcs": {"Dr. Helena": "A skilled veterinarian."},
        "items": ["remedy"],
    },
    "Temple A": {
        "desc": "A peaceful temple with candles and prayer mats.",
        "exits": {"north": "Well", "south": "Temple B", "east": "Cottage I"},
        "npcs": {"Brother Finn": "A temple priest.", "Sister Anne": "A temple maiden."},
        "items": ["prayer beads"],
    },
    "Cottage I": {
        "desc": "A cozy cottage with a small garden.",
        "exits": {"west": "Temple A", "north": "Military Fort I", "south": "Cottage II", "east": "Village Square"},
        "npcs": {"Owen": "A cottage dweller.", "Miriam": "His companion."},
        "items": ["fresh bread"],
    },
    "Village Square": {
        "desc": "The central hub of the village.",
        "exits": {"west": "Cottage I", "north": "Town Hall", "south": "Pub", "east": "Blacksmith"},
        "npcs": {"Darius": "A merchant selling goods.", "Faye": "Another merchant."},
        "items": ["lost coin"],
    },
    "Blacksmith": {
        "desc": "The rhythmic clang of hammer on steel fills the air.",
        "exits": {"west": "Village Square", "north": "Fortune Teller", "south": "Bakery", "east": "Garden"},
        "npcs": {"Thorgrim": "A gruff blacksmith."},
        "items": ["iron ingot"],
    },
    "Garden": {
        "desc": "A beautiful garden with flowers and fruit trees.",
        "exits": {"west": "Blacksmith", "north": "Veterinarian", "south": "Military Fort II"},
        "npcs": {"Iris": "A gardener tending plants."},
        "items": ["wildflower"],
    },
    "Temple B": {
        "desc": "Another temple with different decorations.",
        "exits": {"north": "Temple A", "east": "Cottage II"},
        "npcs": {"Brother Eamon": "Another temple priest."},
        "items": ["sacred oil"],
    },
    "Cottage II": {
        "desc": "A quiet cottage surrounded by wildflowers.",
        "exits": {"west": "Temple B", "north": "Cottage I", "south": "Field West", "east": "Pub"},
        "npcs": {"Isolde": "A solitary woman."},
        "items": ["wildflower bouquet"],
    },
    "Pub": {
        "desc": "A rowdy establishment with ale and laughter.",
        "exits": {"west": "Cottage II", "north": "Village Square", "south": "Cook", "east": "Bakery"},
        "npcs": {"Brennan": "A pub keeper.", "Morrigan": "A barmaid.", "Ronan": "A drunk patron."},
        "items": ["ale mug"],
    },
    "Bakery": {
        "desc": "The air is sweet with fresh bread and pastries.",
        "exits": {"west": "Pub", "north": "Blacksmith", "south": "Spa", "east": "Military Fort II"},
        "npcs": {"Silas": "A baker.", "Winnie": "A baker's apprentice."},
        "items": ["loaf of bread"],
    },
    "Military Fort II": {
        "desc": "Another fortress with Empire soldiers.",
        "exits": {"west": "Bakery", "north": "Garden", "south": "Cottage"},
        "npcs": {"General Vex": "An Empire commander."},
        "items": ["golden insignia"],
    },
    "Field West": {
        "desc": "An open field with crops growing.",
        "exits": {"north": "Temple B", "east": "Field East"},
        "npcs": {"Cain": "A farmer working the land."},
        "items": ["harvested grain"],
    },
    "Field East": {
        "desc": "An open field with crops growing.",
        "exits": {"west": "Field West", "east": "Cook"},
        "npcs": {"Leah": "Another farmer."},
        "items": ["harvested grain"],
    },
    "Cook": {
        "desc": "A kitchen where a talented cook prepares meals.",
        "exits": {"west": "Field East", "north": "Pub", "east": "Spa"},
        "npcs": {"Olivia": "A talented cook."},
        "items": ["spiced bread"],
    },
    "Spa": {
        "desc": "A relaxing spa with warm water.",
        "exits": {"west": "Cook", "north": "Bakery", "east": "Cottage"},
        "npcs": {"Selene": "A spa attendant."},
        "items": ["soap"],
    },
    "Cottage": {
        "desc": "A simple cottage at the edge of the village.",
        "exits": {"west": "Spa", "north": "Military Fort II"},
        "npcs": {"Castor": "A hermit living alone."},
        "items": ["diary"],
    }
}

# --- UNIQUE TALK DIALOGUE FOR EACH NPC ---
NPC_DIALOGUE = {
    # Demo NPCs (kept for compatibility)
    "Villager1": {"default": "Hello there! This is the tutorial area. Try taking that bread when you're ready."},
    "Villager2": {"default": "Nice to meet you. I'm just a simple villager."},
    "Villager3": {"default": "Welcome to our humble village!"},
    "Villager4": {"default": "Hello, friend. Enjoying the tutorial?"},
    "Mayor": {"default": "Welcome to our village. I hope you find what you're looking for."},
    
    # Wood Carver NPCs
    "Marcus": {"default": "Marcus runs his hand along a finished carving: 'Each piece of wood tells a story. You just have to listen carefully enough to hear it.'"},
    "Elena": {"default": "Elena looks up from her work: 'Marcus is teaching me the craft. It's harder than it looks, but there's something magical about bringing wood to life.'"},
    
    # Apothecary NPCs
    "Sage": {"default": "Sage grinds herbs in a mortar: 'The body is like a garden. With the right care and proper nutrients, it will flourish. Neglect it, and weeds will grow.'"},
    "Lyra": {"default": "Lyra bundles dried flowers: 'I gather the rarest herbs from the outer fields. Though these days, with the Empire's presence, it's becoming dangerous to venture out there.'"},
    
    # Prostitute NPCs
    "Vera": {"default": "Vera adjusts her silk scarf with practiced grace: 'Everyone needs comfort in these troubled times. Some find it in conversation, others in... other pursuits. No judgment here, darling.'"},
    "Rose": {"default": "Rose laughs melodically: 'I came here to dance, but stayed because this village needed joy. Even in darkness, especially in darkness, we must find reasons to celebrate.'"},
    
    # Doctor
    "Dr. Aldric": {"default": "Dr. Aldric sterilizes his instruments: 'The Empire's soldiers bring injuries I've never seen before. War breeds innovation in medicine, but I would rather have peace and ignorance.'"},
    
    # Grocer
    "Garrett": {"default": "Garrett arranges apples in a pyramid: 'Fresh from the eastern fields! Well, they were fresh yesterday. Trade has been difficult since the occupation began.'"},
    
    # Well NPCs
    "Thomas": {"default": "Thomas wipes sweat from his brow: 'Backbreaking work, drawing water all day. But someone's got to do it, and the pay keeps my family fed.'"},
    "Sarah": {"default": "Sarah lowers her bucket thoughtfully: 'They say the Empire watches the wells. Something about controlling water means controlling the people. I try not to think about it.'"},
    
    # Military Fort I NPCs
    "Captain Thorne": {"default": "Captain Thorne adjusts his armor: 'I serve the Empire, but I am not blind to suffering. There are orders... and then there is conscience. A soldier must navigate between them.'"},
    "Sergeant Kain": {"default": "Sergeant Kain sharpens his sword: 'Keep moving, civilian. Unless you've business with the garrison, I'd advise you not to linger near the walls.'"},
    
    # Town Hall
    "Mayor Cedric": {"default": "Mayor Cedric studies documents with weary eyes: 'Three artifacts hold the key to our freedom. Bring me the official seal, the crystal ball, and the iron ingot, and we can negotiate peace with The Empire.'"},
    
    # Fortune Teller
    "Mystica": {"default": "Mystica's crystal ball glows faintly: 'I see paths diverging, shadows lengthening. Your destiny intertwines with this village's fate more deeply than you know, traveler.'"},
    
    # Veterinarian
    "Dr. Helena": {"default": "Dr. Helena examines a cat's paw: 'Animals are honest. They don't hide pain or pretend loyalty. If only humans were as straightforward, my job would be much simpler.'"},
    
    # Temple A NPCs
    "Brother Finn": {"default": "Brother Finn kneels in prayer: 'The divine speaks in silence. In this temple, we seek not answers but understanding. Stay as long as you need peace.'"},
    "Sister Anne": {"default": "Sister Anne lights candles: 'We shelter those displaced by the conflict. The Empire respects the temples, for now. It is our sacred duty to remain neutral, though our hearts ache.'"},
    
    # Cottage I NPCs
    "Owen": {"default": "Owen tends his small garden: 'Simple life, simple pleasures. A warm hearth, good food, and Miriam's company. What more could a man ask for in these troubled times?"},
    "Miriam": {"default": "Miriam smiles warmly: 'Owen and I opened our home to travelers when the roads grew dangerous. Everyone needs a safe haven. Consider this yours while you're in the village.'"},
    
    # Village Square NPCs
    "Darius": {"default": "Darius displays his wares: 'Fine goods from across the region! Well, mostly local these days. The Empire's tariffs have made importing... complicated. But I adapt.'"},
    "Faye": {"default": "Faye counts coins carefully: 'Darius handles the customers, I handle the books. Behind every successful merchant is someone good with numbers. And someone skeptical of every deal.'"},
    
    # Blacksmith
    "Thorgrim": {"default": "Thorgrim wipes soot from his face: 'The forge never sleeps. Soldiers need swords, farmers need plows, and everyone needs nails. I provide. It's honest work in dishonest times.'"},
    
    # Garden
    "Iris": {"default": "Iris prunes a rose bush: 'These flowers don't care about politics. They bloom for anyone who tends them. I find that comforting when the world outside grows dark.'"},
    
    # Temple B
    "Brother Eamon": {"default": "Brother Eamon meditates quietly: 'Temple A serves the community. This temple serves contemplation. If you seek solitude, you have found it. If you seek counsel, speak.'"},
    
    # Cottage II
    "Isolde": {"default": "Isolde looks up from her book: 'I came here to be alone, yet I find myself wishing for company. The irony is not lost on me. Stay awhile, if you wish.'"},
    
    # Pub NPCs
    "Brennan": {"default": "Brennan polishes a tankard: 'Best ale in three provinces, if I do say so myself. The Empire's soldiers drink here too. Coin is coin, and neutrality keeps my doors open.'"},
    "Morrigan": {"default": "Morrigan leans on the bar: 'I hear things, working here. Soldiers talk when they drink. If you need information, buy a round. If you need something else... we can discuss that too.'"},
    "Ronan": {"default": "Ronan stares into his empty mug: 'Lost my farm to the Empire's taxes. Lost my dignity to their ale. But I haven't lost hope. Not yet. Pass the pitcher, would you?"},
    
    # Bakery NPCs
    "Silas": {"default": "Silas pulls fresh bread from the oven: 'Thirty years I've baked for this village. Empire or no Empire, people need bread. I provide sustenance. It's my contribution to the resistance.'"},
    "Winnie": {"default": "Winnie shapes dough with flour-covered hands: 'Silas says I have the touch. One day I'll take over the bakery. For now, I'm content to learn and sneak extra rolls to hungry children.'"},
    
    # Military Fort II
    "General Vex": {"default": "General Vex studies tactical maps: 'You stand in the heart of Imperial power here. I suggest you speak carefully, move quickly, and remember that walls have ears.'"},
    
    # Field NPCs
    "Cain": {"default": "Cain leans on his hoe: 'These fields fed the village before the occupation. Now half the harvest goes to the Empire. We work twice as hard for half the reward.'"},
    "Leah": {"default": "Leah shields her eyes from the sun: 'Cain is bitter, but he's right. Still, the soil doesn't care who's in charge. Plant, tend, harvest. It's the one truth I can rely on.'"},
    
    # Cook
    "Olivia": {"default": "Olivia stirs a bubbling pot: 'Spices are my specialty. A pinch of this, a dash of that, and suddenly the same ingredients become something extraordinary. Life is like cooking.'"},
    
    # Spa
    "Selene": {"default": "Selene arranges towels: 'The waters here have healing properties. Body and mind both need care, especially now. Soak away your troubles, if only for an hour.'"},
    
    # Cottage
    "Castor": {"default": "Castor looks up from his journal: 'I came here to write, to think, to escape the world's noise. The village thinks me a hermit. I think of myself as a philosopher in retreat.'"},
}

# --- KISS REACTIONS (Unique for each NPC) ---
KISS_REACTIONS = {
    "Marcus": {
        1: "Marcus's eyes darken with hunger. 'I want to trace every curve of you with my hands.'",
        2: "Marcus pins you against his workbench, breath hot against your neck. 'Let me craft you into ecstasy.'",
        3: "Marcus tears off your clothes desperately. 'I need to feel you wrapped around me, taking every inch.'"
    },
    "Elena": {
        1: "Elena bites her lip, eyes dropping to your mouth. 'I want to taste every part of you... slowly.'",
        2: "Elena pushes you onto her bed, climbing atop you. 'I've been imagining this for so long.'",
        3: "Elena grinds against you, moaning. 'Please, I need you inside me, filling me completely.'"
    },
    "Sage": {
        1: "Sage's gaze lingers on your lips. 'Some pleasures require deep... thorough exploration.'",
        2: "Sage presses you against the alchemy table, hands roaming. 'Let me brew something hot between us.'",
        3: "Sage tears at your clothes, ancient eyes burning. 'I want to fuck you until you forget your own name.'"
    },
    "Lyra": {
        1: "Lyra's fingers brush your thigh. 'I want to discover how you taste... every intimate flavor.'",
        2: "Lyra pushes you into her herb garden, climbing on top. 'I need to feel you deep inside my roots.'",
        3: "Lyra spreads herself for you, begging. 'Claim me, fill me with your seed, make me yours completely.'"
    },
    "Vera": {
        1: "Vera's eyes rake over your body. 'I wonder how many ways I can make you scream my name.'",
        2: "Vera shoves you onto the stage, straddling you. 'Let me put on a private show just for you.'",
        3: "Vera rides you desperately, nails digging in. 'Fuck me like you own me, make me your whore.'"
    },
    "Rose": {
        1: "Rose sways closer, hips brushing yours. 'I want to move with you in a different kind of dance...'",
        2: "Rose pulls you into the shadows, hand sliding down your pants. 'Let me feel your rhythm against me.'",
        3: "Rose spreads her legs, pulling you between them. 'Take me here, hard and fast, I need you now.'"
    },
    "Dr. Aldric": {
        1: "Dr. Aldric's eyes drop to your chest. 'Your vital signs suggest you need... intimate examination.'",
        2: "Dr. Aldric bends you over his desk, lifting your skirt. 'Time for a very thorough physical.'",
        3: "Dr. Aldric thrusts into you on the examination table. 'Your body responds perfectly to my treatment.'"
    },
    "Garrett": {
        1: "Garrett licks his lips, staring at yours. 'I bet you're sweeter than anything in my cart...'",
        2: "Garrett pushes you against his fruit stand, hand cupping your ass. 'Let me taste your ripe fruit.'",
        3: "Garrett lifts you onto his cart, spreading your thighs. 'I want to feast on you until you drip for me.'"
    },
    "Thomas": {
        1: "Thomas stares at your mouth, swallowing hard. 'I want to drink you in like cool water...'",
        2: "Thomas presses you against the well, hardness obvious against you. 'Let me quench this thirst inside you.'",
        3: "Thomas takes you roughly by the well, grunting. 'So wet for me, milking my cock like you were made for it.'"
    },
    "Sarah": {
        1: "Sarah's eyes sparkle with desire. 'I want to worship every inch of your beautiful body...'",
        2: "Sarah pulls you into the barn, hands under your clothes. 'Let me show you what I've been fantasizing about.'",
        3: "Sarah begs on her knees in the hay, desperate. 'Please, I need to feel you pumping into me, claiming me.'"
    },
    "Captain Thorne": {
        1: "Captain Thorne's eyes burn with hunger. 'I want to command your body to submit completely to mine.'",
        2: "Captain Thorne shoves you against the ship's mast, grinding hard. 'You've been begging for this discipline.'",
        3: "Captain Thorne takes you roughly against the railing. 'Scream for me, let the crew hear who owns this cunt.'"
    },
    "Sergeant Kain": {
        1: "Sergeant Kain's gaze drops to your body. 'I want to explore your terrain... every intimate valley.'",
        2: "Sergeant Kain pushes you into the barracks, tearing at your uniform. 'Let me inspect you thoroughly, soldier.'",
        3: "Sergeant Kain bends you over the cot, taking you hard. 'So tight for me, taking every inch like a good recruit.'"
    },
    "Mayor Cedric": {
        1: "Mayor Cedric's eyes darken with lust. 'I want to govern your body with my tongue...'",
        2: "Mayor Cedric locks his office door, pushing you onto the desk. 'Time for some executive privilege.'",
        3: "Mayor Cedric fucks you on his desk, papers flying. 'This tight pussy is all the constituency I need.'"
    },
    "Mystica": {
        1: "Mystica's eyes glow with sexual hunger. 'The stars align for us to join flesh to flesh...'",
        2: "Mystica summons bindings to hold you down, stripping you bare. 'Let me read your pleasure in the cosmos.'",
        3: "Mystica rides you with supernatural intensity, screaming. 'Your cock channels cosmic power through my body!'"
    },
    "Dr. Helena": {
        1: "Dr. Helena's eyes drop to your groin. 'I need to examine your most sensitive areas... very closely.'",
        2: "Dr. Helena pushes you into the stable, hand stroking your bulge. 'Let me treat this swelling personally.'",
        3: "Dr. Helena takes you in the hay, moaning. 'Your breeding potential is exceptional, fill me with your seed.'"
    },
    "Brother Finn": {
        1: "Brother Finn's eyes burn with repressed desire. 'I want to commit sweet sins with your holy body...'",
        2: "Brother Finn pushes you into the confessional, hands everywhere. 'Bless me with your carnal forgiveness.'",
        3: "Brother Finn takes you on the altar, blaspheming. 'God forgive me, your cunt feels like salvation itself.'"
    },
    "Sister Anne": {
        1: "Sister Anne blushes, eyes dropping to your lips. 'I want to know the taste of forbidden fruit...'",
        2: "Sister Anne pulls you into the bell tower, touching herself. 'Show me what the scriptures kept secret.'",
        3: "Sister Anne rides you as bells ring out, screaming. 'Yes! Fill this holy vessel with your sinful seed!'"
    },
    "Owen": {
        1: "Owen's eyes smolder with building heat. 'I want to build something hot and wet between us...'",
        2: "Owen pushes you against his workbench, lifting you up. 'Let me nail you properly, hard and deep.'",
        3: "Owen takes you from behind over the sawhorse, grunting. 'Taking my cock so well, milking me dry.'"
    },
    "Miriam": {
        1: "Miriam's breath quickens, eyes hungry. 'I want to feel your hands everywhere on my aching body...'",
        2: "Miriam pulls you into the linen closet, hiking up her skirt. 'Please, I've been so lonely, so empty...'",
        3: "Miriam wraps her legs around you, begging. 'Fill my emptiness, pump your warmth deep inside me, please!'"
    },
    "Darius": {
        1: "Darius's merchant eyes appraise your body. 'I want to sample your goods... thoroughly, privately.'",
        2: "Darius pushes you into his treasure room, hands greedy on your skin. 'You're the finest treasure here.'",
        3: "Darius takes you atop gold coins, coins clinking. 'This pussy is priceless, milking me like a velvet vice.'"
    },
    "Faye": {
        1: "Faye licks her lips, staring at your body. 'I want to negotiate a long-term lease on your pleasure...'",
        2: "Faye bends you over her counting table, hiking her skirt. 'Time to balance these books with our bodies.'",
        3: "Faye rides you on the ledger books, screaming. 'Best investment ever, this tight cunt pays dividends!'"
    },
    "Thorgrim": {
        1: "Thorgrim's eyes burn like forge-fire. 'I want to heat you up, hammer you until you glow...'",
        2: "Thorgrim lifts you onto his anvil, spreading your legs. 'Time to temper this steel inside your heat.'",
        3: "Thorgrim pounds into you over the anvil, sparks flying. 'Taking my hammer like a proper forge-slut!'"
    },
    "Iris": {
        1: "Iris's fingers brush your groin like petals. 'I want to bloom open for you, show you my nectar...'",
        2: "Iris pulls you into the greenhouse, lying back among flowers. 'Come plant your seed in fertile ground.'",
        3: "Iris wraps her legs around you in the dirt, moaning. 'Pollinate me, fill my flower with your hot pollen!'"
    },
    "Brother Eamon": {
        1: "Brother Eamon's eyes betray sinful hunger. 'I want to worship at the altar of your naked flesh...'",
        2: "Brother Eamon pushes you into the sacristy, tearing at robes. 'Let me taste this heavenly corruption.'",
        3: "Brother Eamon takes you on the vestments, blaspheming. 'Your sinful hole is tighter than prayer!'"
    },
    "Isolde": {
        1: "Isolde's lonely eyes fill with desperate need. 'I want to feel alive inside, filled completely...'",
        2: "Isolde pulls you into her tower, clawing at your clothes. 'End this emptiness, make me whole again.'",
        3: "Isolde begs on her tower bed, spreading wide. 'Please, fuck away my loneliness, fill me with your heat!'"
    },
    "Brennan": {
        1: "Brennan's eyes drop to your body, hungry. 'I want to get drunk on your taste, your smell...'",
        2: "Brennan pushes you into the ale cellar, hand down your pants. 'Let me tap this keg, drink you dry.'",
        3: "Brennan takes you against the barrels, sloshing. 'So wet and tight, better than any ale I've ever had!'"
    },
    "Morrigan": {
        1: "Morrigan's sultry smile promises sin. 'I want to serve you something stiff and intoxicating...'",
        2: "Morrigan pulls you behind the bar, hand stroking your bulge. 'Let me pour you something special, love.'",
        3: "Morrigan rides you on the bar top, bottles rattling. 'Best ride in the house, this pussy never closes!'"
    },
    "Ronan": {
        1: "Ronan's eyes focus with sober lust. 'I want to lose myself in your body instead of the bottle...'",
        2: "Ronan pushes you into the back room, hands desperate. 'You're the only fix I need, the only high.'",
        3: "Ronan takes you against the wall, grunting. 'Sober and still addicted, milking my cock like a drug.'"
    },
    "Silas": {
        1: "Silas licks flour from his fingers, staring at you. 'I want to knead your soft flesh, taste your dough...'",
        2: "Silas pushes you onto the kneading table, flour flying. 'Time to work this dough properly, deep and slow.'",
        3: "Silas pounds into you on the table, covered in flour. 'Rising so well, taking my loaf to the hilt!'"
    },
    "Winnie": {
        1: "Winnie's eyes sparkle with innocent curiosity. 'I want to learn what makes you moan and shiver...'",
        2: "Winnie pulls you into the pantry, hands exploring. 'Teach me everything, I want to know all of you.'",
        3: "Winnie begs on the flour sacks, eager. 'Show me how it works, put it inside me, teach me everything!'"
    },
    "General Vex": {
        1: "General Vex's eyes burn with conquest. 'I want to invade your territory, claim every inch...'",
        2: "General Vex shoves you onto the war table, pinning you down. 'Time to establish dominance, soldier.'",
        3: "General Vex takes you on strategy maps, grunting. 'Surrender this territory, milk my victory into you.'"
    },
    "Cain": {
        1: "Cain's earthy gaze drops to your body. 'I want to plant my seed deep in your fertile soil...'",
        2: "Cain pushes you into the barn, hands rough with calluses. 'Time to plow this field properly, deep.'",
        3: "Cain takes you in the hayloft, grunting. 'Such a fertile furrow, taking my seed like nature intended.'"
    },
    "Leah": {
        1: "Leah's eyes smolder with rural hunger. 'I want to feel you plowing my fields, sowing deep...'",
        2: "Leah pulls you into the corn rows, hiking up her skirt. 'Come harvest what I've been growing for you.'",
        3: "Leah rides you in the dirt, screaming. 'Plant it deep, farmer, fill my field with your hot crop!'"
    },
    "Olivia": {
        1: "Olivia licks her lips, appraising your body. 'I want to taste you, savor every drop of your essence...'",
        2: "Olivia pushes you onto the kitchen counter, spreading her legs. 'Let me cook up something hot between us.'",
        3: "Olivia rides you on the prep table, utensils clattering. 'Best dish I've ever prepared, milking me dry!'"
    },
    "Selene": {
        1: "Selene's soothing touch becomes electric. 'I want to massage away every barrier between our bodies...'",
        2: "Selene pulls you into the hot springs, naked and eager. 'Let the water hide what we're about to do.'",
        3: "Selene rides you in the steaming water, splashing. 'So deep inside, healing me with your hot spring!'"
    },
    "Castor": {
        1: "Castor's hermit eyes burn with sudden hunger. 'I want to explore your caves, map your hidden places...'",
        2: "Castor pushes you into his cave dwelling, desperate for touch. 'End my solitude with your body, please.'",
        3: "Castor takes you on furs by the fire, grunting. 'So warm and welcoming, better than any lonely night.'"
    },
}

# --- DEMO WORLD (4-house tutorial) ---
DEMO_WORLD = {
    "House A": {
        "desc": "A cozy house with a warm interior.",
        "exits": {"south": "House C", "east": "House B"},
        "npcs": {"Villager1": "A friendly villager."},
        "items": ["bread"],
    },
    "House B": {
        "desc": "Another house, slightly larger than A.",
        "exits": {"west": "House A", "south": "House D"},
        "npcs": {"Villager2": "Another villager."},
        "items": [],
    },
    "House C": {
        "desc": "A house on the western side.",
        "exits": {"north": "House A", "east": "House D"},
        "npcs": {"Villager3": "A third villager."},
        "items": [],
    },
    "House D": {
        "desc": "The fourth and final house.",
        "exits": {"north": "House B", "west": "House C"},
        "npcs": {"Villager4": "A fourth villager."},
        "items": [],
    }
}

# --- GAME STATE ---
class GameState:
    def __init__(self):
        self.inventory = []
        self.current_location = "Village Square"
        self.message = "Welcome!"
        self.game_over = False
        self.kiss_levels = {}
        self.last_command = ""
        self.username = None
        self.gender = None
        self.name = None
        self.game_mode = None  # 'quickstart', 'demo', or 'full'
        self.demo_stage = 0  # for demo progression
        self.outer_ring_unlocked = False  # tracks if outer ring is accessible

# --- INPUT HANDLER ---
def get_input(stdscr, row, col, max_len, state, main_width):
    """Get user input with up arrow support."""
    current_input = ""
    
    while True:
        stdscr.attron(curses.A_UNDERLINE)
        stdscr.addstr(row, col, " " * (main_width - 2))
        stdscr.addstr(row, col, current_input[:main_width - 2])
        stdscr.attroff(curses.A_UNDERLINE)
        stdscr.refresh()
        
        try:
            ch = stdscr.getch()
            if ch == curses.KEY_UP:
                current_input = state.last_command
            elif ch in [curses.KEY_BACKSPACE, 127, 8]:
                current_input = current_input[:-1]
            elif ch == ord('\n') or ch == curses.KEY_ENTER or ch == 10 or ch == 13:
                result = current_input.strip().lower()
                if result:
                    state.last_command = result
                return result
            elif 32 <= ch <= 126 and len(current_input) < max_len:
                current_input += chr(ch)
        except:
            pass

# --- MAP DISPLAY ---
def is_outer_ring(location_name):
    """Check if a location is on the outer ring (only accessible after freeing village)"""
    if location_name not in LOCATION_TO_POS:
        return False
    pos, row, col = LOCATION_TO_POS[location_name]
    # Outer ring: row 0, row 4, col 0, col 4
    return row == 0 or row == 4 or col == 0 or col == 4

def draw_map(stdscr, start_col, start_row, current_location, world_data):
    """Draw a 5x5 grid map showing current position."""
    if current_location not in LOCATION_TO_POS:
        return
    
    _, player_row, player_col = LOCATION_TO_POS[current_location]
    
    # Draw header
    stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
    stdscr.addstr(start_row, start_col, "MAP")
    stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)
    
    # Draw 5x5 grid
    map_row = start_row + 1
    for row in range(5):
        map_col = start_col
        for col in range(5):
            if row == player_row and col == player_col:
                stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                stdscr.addstr(map_row, map_col, "[X]")
                stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
            else:
                stdscr.addstr(map_row, map_col, "[ ]")
            map_col += 4
        map_row += 1
    
    # Show current location
    stdscr.attron(curses.color_pair(3))
    stdscr.addstr(start_row + 7, start_col, f"At: {current_location[:15]}")
    stdscr.attroff(curses.color_pair(3))

# --- USER AUTHENTICATION ---
def load_users():
    """Load users from userdata.txt"""
    users = {}
    if os.path.exists("userdata.txt"):
        with open("userdata.txt", "r") as f:
            for line in f:
                parts = line.strip().split(":")
                if len(parts) == 4:
                    username, password, gender, name = parts
                    users[username] = (password, gender, name)
    return users

def save_users(users):
    """Save users to userdata.txt"""
    with open("userdata.txt", "w") as f:
        for username, (password, gender, name) in users.items():
            f.write(f"{username}:{password}:{gender}:{name}\n")

def authenticate_user(stdscr, width, height):
    """Handle login/signup flow"""
    state = GameState()
    users = load_users()
    
    while True:
        stdscr.clear()
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(2, 10, "--- LOGIN / SIGN UP ---")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        stdscr.addstr(5, 5, "Username:")
        stdscr.addstr(6, 5, "_" * 20)
        stdscr.refresh()
        
        username_input = get_input(stdscr, 6, 5, 20, state, width - 10)
        
        if username_input in users:
            # Try to login
            stdscr.clear()
            stdscr.addstr(5, 5, "Password:")
            stdscr.addstr(6, 5, "_" * 20)
            stdscr.refresh()
            
            password_input = get_input(stdscr, 6, 5, 20, state, width - 10)
            
            if users[username_input][0] == password_input:
                state.username = username_input
                state.gender = users[username_input][1]
                state.name = users[username_input][2]
                return state
            else:
                stdscr.clear()
                stdscr.addstr(5, 5, "Wrong password! Try again.")
                stdscr.refresh()
                stdscr.getch()
        else:
            # Offer to create account
            stdscr.clear()
            stdscr.attron(curses.color_pair(4))
            stdscr.addstr(5, 5, f"Account '{username_input}' not found.")
            stdscr.addstr(6, 5, "Create new account? (y/n)")
            stdscr.attroff(curses.color_pair(4))
            stdscr.refresh()
            
            response = stdscr.getch()
            if chr(response).lower() == 'y':
                stdscr.clear()
                stdscr.addstr(5, 5, "Password:")
                stdscr.addstr(6, 5, "_" * 20)
                stdscr.refresh()
                password_input = get_input(stdscr, 6, 5, 20, state, width - 10)
                
                stdscr.clear()
                stdscr.addstr(5, 5, "Gender (M/F/Other):")
                stdscr.addstr(6, 5, "_" * 20)
                stdscr.refresh()
                gender_input = get_input(stdscr, 6, 5, 20, state, width - 10)
                
                stdscr.clear()
                stdscr.addstr(5, 5, "Name:")
                stdscr.addstr(6, 5, "_" * 20)
                stdscr.refresh()
                name_input = get_input(stdscr, 6, 5, 20, state, width - 10)
                
                users[username_input] = (password_input, gender_input, name_input)
                save_users(users)
                
                state.username = username_input
                state.gender = gender_input
                state.name = name_input
                return state

# --- START SCREEN ---
def start_screen(stdscr):
    """Display start screen menu"""
    state = GameState()
    height, width = stdscr.getmaxyx()
    
    curses.start_color()
    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    
    curses.curs_set(0)
    stdscr.nodelay(False)
    
    selected = 0
    options = ["Log In / Sign Up", "Demo Game", "Quickstart"]
    
    while True:
        stdscr.clear()
        
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(5, width // 2 - 10, "VILLAGE GAME")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        stdscr.addstr(10, width // 2 - 10, "Select an option:")
        
        for i, option in enumerate(options):
            if i == selected:
                stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
                stdscr.addstr(12 + i * 2, width // 2 - 10, f"> {option}")
                stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
            else:
                stdscr.addstr(12 + i * 2, width // 2 - 10, f"  {option}")
        
        stdscr.refresh()
        
        ch = stdscr.getch()
        if ch == curses.KEY_UP:
            selected = (selected - 1) % len(options)
        elif ch == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)
        elif ch == ord('\n') or ch == 10 or ch == 13:
            if selected == 0:
                return authenticate_user(stdscr, width, height)
            elif selected == 1:
                state.game_mode = 'demo'
                return state
            elif selected == 2:
                state.game_mode = 'quickstart'
                return state

# --- DEMO MODE ---
def demo_game(stdscr, state):
    """Run the demo game"""
    state.current_location = "House A"
    state.message = "Welcome to the tutorial! Let's start by talking to Villager1."
    state.demo_stage = 0
    
    height, width = stdscr.getmaxyx()
    main_width = width - 20
    inv_start = main_width + 1
    
    while not state.game_over:
        stdscr.clear()
        
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(0, 0, "--- DEMO MODE ---")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        if state.current_location in DEMO_WORLD:
            stdscr.addstr(2, 0, f"LOCATION: {state.current_location}")
            desc = DEMO_WORLD[state.current_location]["desc"]
            wrapped_desc = textwrap.fill(desc, width=main_width - 2)
            row = 3
            for line in wrapped_desc.split('\n'):
                if row < 9:
                    stdscr.addstr(row, 0, line)
                    row += 1
        
        stdscr.attron(curses.color_pair(4))
        stdscr.addstr(10, 0, "+" + "-" * (main_width - 2) + "+")
        msg_wrapped = textwrap.fill(state.message, width=main_width - 4)
        row = 11
        for line in msg_wrapped.split('\n'):
            if row < 13:
                stdscr.addstr(row, 2, line)
                row += 1
        stdscr.addstr(13, 0, "+" + "-" * (main_width - 2) + "+")
        stdscr.attroff(curses.color_pair(4))
        
        stdscr.attron(curses.color_pair(5))
        stdscr.addstr(0, inv_start, "INVENTORY")
        stdscr.attroff(curses.color_pair(5))
        stdscr.addstr(1, inv_start, "-" * 18)
        
        if state.inventory:
            inv_row = 2
            for item in state.inventory:
                if inv_row < height - 2:
                    stdscr.addstr(inv_row, inv_start, f"* {item}")
                    inv_row += 1
        else:
            stdscr.addstr(2, inv_start, "(empty)")
        
        if height > 18:
            stdscr.addstr(15, 0, "Commands: talk <name>, take <item>, w/a/s/d (move), q (quit)")
        
        stdscr.refresh()
        curses.noecho()
        curses.cbreak()
        stdscr.keypad(True)
        
        input_row = min(17, height - 2)
        input_str = get_input(stdscr, input_row, 0, 100, state, main_width)
        
        if not input_str:
            continue
        
        if input_str == 'q' or input_str == 'quit':
            state.game_over = True
        elif input_str == 'w':
            demo_move("north", state, DEMO_WORLD)
        elif input_str == 's':
            demo_move("south", state, DEMO_WORLD)
        elif input_str == 'a':
            demo_move("west", state, DEMO_WORLD)
        elif input_str == 'd':
            demo_move("east", state, DEMO_WORLD)
        elif input_str.startswith('talk '):
            target = input_str[5:].strip()
            npcs_here = DEMO_WORLD.get(state.current_location, {}).get("npcs", {})
            
            if any(npc.lower() == target for npc in npcs_here):
                actual_name = next(npc for npc in npcs_here if npc.lower() == target)
                # Use NPC_DIALOGUE for demo NPCs too
                dialogue = NPC_DIALOGUE.get(actual_name, {}).get("default", "They have nothing to say.")
                state.message = f"{actual_name}: {dialogue}"
                
                if state.demo_stage == 0 and actual_name == "Villager1":
                    state.demo_stage = 1
                elif state.demo_stage == 1:
                    state.message += " Now try to take the bread!"
            else:
                state.message = f"There is no one named {target} here."
        elif input_str.startswith('take '):
            item = input_str[5:].strip()
            items_here = DEMO_WORLD.get(state.current_location, {}).get("items", [])
            if any(i.lower() == item for i in items_here):
                actual_item = next(i for i in items_here if i.lower() == item)
                state.inventory.append(actual_item)
                state.message = f"You took the {actual_item}."
                if state.demo_stage == 1:
                    state.demo_stage = 2
                    state.message += " Good! Now navigate to House B and try talking to Villager2."
            else:
                state.message = f"There is no {item} here."
        elif input_str.startswith('kiss '):
            target = input_str[5:].strip()
            npcs_here = DEMO_WORLD.get(state.current_location, {}).get("npcs", {})
            if any(npc.lower() == target for npc in npcs_here):
                actual_name = next(npc for npc in npcs_here if npc.lower() == target)
                # Demo kiss reactions
                level = state.kiss_levels.get(actual_name, 0)
                if level == 0:
                    state.message = f"{actual_name} blushes. 'Oh! Well, that's unexpected in the tutorial!'"
                elif level == 1:
                    state.message = f"{actual_name} smiles. 'You're quite forward, aren't you?'"
                else:
                    state.message = f"{actual_name} laughs. 'You really like kissing tutorial NPCs!'"
                state.kiss_levels[actual_name] = level + 1
            else:
                state.message = f"There is no one named {target} here."
        elif input_str == 'look':
            loc = DEMO_WORLD.get(state.current_location, {})
            npcs = loc.get("npcs", {})
            items = loc.get("items", [])
            npc_list = ", ".join(npcs.keys()) if npcs else "no one"
            item_list = ", ".join(items) if items else "nothing"
            state.message = f"Here you see: {npc_list}. Items: {item_list}."
        else:
            state.message = "I don't understand that command."

def demo_move(direction, state, world):
    """Move in demo world"""
    current = state.current_location
    loc_data = world.get(current, {})
    exits = loc_data.get("exits", {})
    
    if direction in exits:
        destination = exits[direction]
        state.current_location = destination
        state.message = f"You head {direction} to the {destination}."
    else:
        state.message = "You cannot go that way."

# --- MAIN GAME ---
def main_game(stdscr, state):
    """Main game loop"""
    if state.game_mode == 'demo':
        demo_game(stdscr, state)
        return
    
    # Quickstart or full game
    state.current_location = "Village Square"
    state.message = "Welcome to the village! Explore and talk to villagers."
    
    height, width = stdscr.getmaxyx()
    main_width = width - 20
    inv_start = main_width + 1
    
    while not state.game_over:
        stdscr.clear()
        
        stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
        mode_str = "QUICKSTART" if state.game_mode == 'quickstart' else "FULL GAME"
        stdscr.addstr(0, 0, f"--- VILLAGE GAME ({mode_str}) ---")
        stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)
        
        if state.current_location in WORLD:
            stdscr.addstr(2, 0, f"LOCATION: {state.current_location}")
            desc = WORLD[state.current_location]["desc"]
            wrapped_desc = textwrap.fill(desc, width=main_width - 2)
            row = 3
            for line in wrapped_desc.split('\n'):
                if row < 9:
                    stdscr.addstr(row, 0, line)
                    row += 1
        
        stdscr.attron(curses.color_pair(4))
        stdscr.addstr(10, 0, "+" + "-" * (main_width - 2) + "+")
        msg_wrapped = textwrap.fill(state.message, width=main_width - 4)
        row = 11
        for line in msg_wrapped.split('\n'):
            if row < 13:
                stdscr.addstr(row, 2, line)
                row += 1
        stdscr.addstr(13, 0, "+" + "-" * (main_width - 2) + "+")
        stdscr.attroff(curses.color_pair(4))
        
        # Draw map
        draw_map(stdscr, inv_start, 0, state.current_location, WORLD)
        
        stdscr.attron(curses.color_pair(5))
        stdscr.addstr(10, inv_start, "INVENTORY")
        stdscr.attroff(curses.color_pair(5))
        stdscr.addstr(11, inv_start, "-" * 18)
        
        if state.inventory:
            inv_row = 12
            for item in state.inventory:
                if inv_row < height - 2:
                    stdscr.addstr(inv_row, inv_start, f"* {item}")
                    inv_row += 1
        else:
            stdscr.addstr(12, inv_start, "(empty)")
        
        # Draw kiss levels
        stdscr.attron(curses.color_pair(3))
        kiss_start = min(16, height - 8)
        stdscr.addstr(kiss_start, inv_start, "Romance")
        stdscr.attroff(curses.color_pair(3))
        stdscr.addstr(kiss_start + 1, inv_start, "-" * 18)
        
        kiss_row = kiss_start + 2
        for npc, level in state.kiss_levels.items():
            if kiss_row < height - 2:
                hearts = "*" * min(level, 3)
                stdscr.addstr(kiss_row, inv_start, f"{npc[:15]}: {hearts}")
                kiss_row += 1
        
        if state.outer_ring_unlocked:
            stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
            stdscr.addstr(15, 0, "OUTER RING UNLOCKED! The village is free!")
            stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
        elif height > 18:
            stdscr.addstr(15, 0, "Commands: look, talk <name>, take <item>, w/a/s/d (move), q (quit)")
        
        stdscr.refresh()
        curses.noecho()
        curses.cbreak()
        stdscr.keypad(True)
        
        input_row = min(17, height - 2)
        input_str = get_input(stdscr, input_row, 0, 100, state, main_width)
        
        if not input_str:
            continue
        
        if input_str == 'q' or input_str == 'quit':
            state.game_over = True
        elif input_str == 'w':
            move("north", state, WORLD)
        elif input_str == 's':
            move("south", state, WORLD)
        elif input_str == 'a':
            move("west", state, WORLD)
        elif input_str == 'd':
            move("east", state, WORLD)
        elif input_str == 'look':
            loc = WORLD.get(state.current_location, {})
            npcs = loc.get("npcs", {})
            items = loc.get("items", [])
            npc_list = ", ".join(npcs.keys()) if npcs else "no one"
            item_list = ", ".join(items) if items else "nothing"
            state.message = f"Here you see: {npc_list}. Items: {item_list}."
        elif input_str.startswith('talk '):
            target = input_str[5:].strip()
            npcs_here = WORLD.get(state.current_location, {}).get("npcs", {})
            
            if any(npc.lower() == target for npc in npcs_here):
                actual_name = next(npc for npc in npcs_here if npc.lower() == target)
                
                # Check if talking to Mayor with all 3 required items
                if actual_name == "Mayor Cedric" and state.current_location == "Town Hall":
                    required_items = ["official seal", "crystal ball", "iron ingot"]
                    inventory_lower = [i.lower() for i in state.inventory]
                    has_all = all(item in inventory_lower for item in required_items)
                    
                    if has_all:
                        state.message = f"{actual_name}: 'You have done it! The three artifacts of power! With these, we can negotiate peace with The Empire. You have freed our village!' [OUTER RING UNLOCKED!]"
                        state.outer_ring_unlocked = True
                        # Remove items from inventory
                        for item in required_items:
                            for i in state.inventory[:]:  # Use slice copy to avoid modification during iteration
                                if i.lower() == item:
                                    state.inventory.remove(i)
                                    break
                    else:
                        missing = []
                        for item in required_items:
                            if item not in inventory_lower:
                                missing.append(item)
                        state.message = f"{actual_name}: 'Bring me the three artifacts: {', '.join(missing)}. Only then can we negotiate peace.'"
                else:
                    # Use unique dialogue from NPC_DIALOGUE
                    dialogue = NPC_DIALOGUE.get(actual_name, {}).get("default", "They have nothing to say.")
                    state.message = f"{actual_name}: {dialogue}"
            else:
                state.message = f"There is no one named {target} here."
        elif input_str.startswith('take '):
            item = input_str[5:].strip()
            items_here = WORLD.get(state.current_location, {}).get("items", [])
            if any(i.lower() == item for i in items_here):
                actual_item = next(i for i in items_here if i.lower() == item)
                state.inventory.append(actual_item)
                WORLD[state.current_location]["items"].remove(actual_item)  # Remove from world
                state.message = f"You took the {actual_item}."
            else:
                state.message = f"There is no {item} here."
        elif input_str.startswith('kiss '):
            target = input_str[5:].strip()
            npcs_here = WORLD.get(state.current_location, {}).get("npcs", {})
            if any(npc.lower() == target for npc in npcs_here):
                actual_name = next(npc for npc in npcs_here if npc.lower() == target)
                level = state.kiss_levels.get(actual_name, 0)
                
                # Get unique reaction from KISS_REACTIONS dictionary
                if actual_name in KISS_REACTIONS:
                    reaction_level = min(level + 1, 3)  # Max 3 levels
                    state.message = KISS_REACTIONS[actual_name][reaction_level]
                else:
                    # Fallback generic response
                    if level == 0:
                        state.message = f"{actual_name}'s eyes widen. 'I want you,' they whisper."
                    elif level == 1:
                        state.message = f"{actual_name} pulls you close. 'I'm falling for you.'"
                    else:
                        state.message = f"{actual_name} holds you tightly. 'I love you.'"
                
                state.kiss_levels[actual_name] = level + 1
            else:
                state.message = f"There is no one named {target} here to kiss."
        else:
            state.message = "I don't understand that command."

def move(direction, state, world):
    """Move in main game"""
    current = state.current_location
    loc_data = world.get(current, {})
    exits = loc_data.get("exits", {})
    
    if direction in exits:
        destination = exits[direction]
        
        # Check if trying to access outer ring without unlocking
        if not state.outer_ring_unlocked and is_outer_ring(destination):
            state.message = "The outer areas are sealed off by the Empire's barricades. You must free the village first."
            return
        
        state.current_location = destination
        state.message = f"You head {direction} to the {destination}."
    else:
        state.message = "You cannot go that way."

def main(stdscr):
    state = start_screen(stdscr)
    main_game(stdscr, state)

if __name__ == "__main__":
    curses.wrapper(main)
