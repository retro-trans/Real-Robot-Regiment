"""English content for image text (used by gfx.py). Keys are texture names."""
PS = '"PlayStation 2" memory card (8MB)'
MC = {
 'm00': f'Save data to the {PS}\nin MEMORY CARD slot 1.\nIs this OK?',
 'm01': f'Checking the {PS}.',
 'm02': 'At least 63 KB of free space is needed\nto save data for this application.\nSave now?',
 'm03': 'Existing game data will be overwritten.\nIs this OK?',
 'm04': f'Saving game data. Do not remove the\n{PS}.',
 'm05': 'Save complete.',
 'm06': f'There is not enough free space on the {PS}.\nAt least 63 KB of free space is needed to save data for this application.',
 'm07': f'No {PS} is inserted\nin MEMORY CARD slot 1.',
 'm08': f'The {PS} is not formatted.\nFormat it now?',
 'm09': f'Formatting. Do not remove the\n{PS}.',
 'm10': f'Formatting of the {PS}\nwill be canceled. Is this OK?',
 'm11': 'Format complete.', 'm12': 'Format failed.',
 'm13': 'Quit saving?', 'm14': 'Save failed.',
 'm15': f'Load data from the {PS}\nin MEMORY CARD slot 1.\nIs this OK?',
 'm16': 'Load game data.\nIs this OK?',
 'm17': f'Loading game data. Do not remove the\n{PS}.',
 'm18': 'Load complete.', 'm19': f'The {PS} is not formatted.',
 'm20': f'No {PS} is inserted\nin MEMORY CARD slot 1.',
 'm21': f'There is no game data on the {PS}.', 'm22': 'Load failed.'}
COPY = {'copy4': 'TOHOKUSHINSHA', 'copy3': 'TOEI', 'copy2': 'DYNAMIC PLANNING', 'copy1': 'SOTSU AGENCY · SUNRISE', 'copy0': 'ASHI PRODUCTIONS'}
OPT = {'optmes03': 'Exit the option menu.', 'optmes02': 'Save and load data, and set auto-save.', 'optmes01': 'Change the controller settings.', 'optmes00': 'Change the in-game sound settings.'}
BGM = {2: 'Prologue', 3: 'Character Select', 4: 'Title', 5: 'Name Entry', 7: 'Intermission 1', 8: 'Intermission 2', 9: 'Intermission 3', 10: 'Intermission 4', 11: 'Intermission 5',
 16: 'Continue', 17: 'Game Over', 18: 'Fly! Gundam', 19: 'My Heart Is Clear and Serene - Yet This Palm Is Like Raging Fire', 20: 'I Am Great Mazinger', 21: 'Getter Robo!', 22: 'Mazinger Z',
 23: 'Enemy Raid', 24: 'Encounters', 25: 'BEYOND THE TIME - Beyond the Möbius Universe', 28: 'Dunbine Flies', 29: 'Love Is a Miracle', 30: 'Theme of Combattler V',
 31: 'Stand Up! Fighting General Daimos', 32: 'Come Here! Daitarn 3', 33: 'I Am Akira', 34: 'Flickerei Geist', 35: 'Hollow Soul'}
ENEMY = {0: 'Magella Attack', 1: 'Dorome', 2: 'Zaku', 3: 'Zeifer', 4: 'Marasai', 5: 'Asshimar', 6: 'Garada K7', 7: 'Bado', 8: 'Drumlo', 9: 'Gundam Mk-II', 10: 'Dom', 11: 'Rick Dom', 12: 'Serpent', 13: 'Leprechaun',
 14: 'Mecha Tekkoki', 15: 'Mass-Prod. Great Mazinger', 16: 'Gildeen', 17: 'Master Gundam', 18: 'Leo', 19: 'Zubanzer', 20: 'Zamel', 21: 'Death Army', 22: 'Saki', 23: 'Gundam Head', 25: 'Alles Geist',
 29: 'Devil Gundam', 30: 'Psycho Gundam', 32: 'Combined Hyakki Robot', 34: 'Giant Sharkin', 35: 'Big Garuda', 36: 'Zonne Kaiser', 37: 'Fake Dancougar', 38: 'Qubeley', 39: 'The O', 40: 'Zwarth', 41: 'Mecha Anchuki',
 42: 'Mecha Kokakuki', 43: 'Mecha Rinmaki', 44: 'Getter Dragon', 45: 'Hyper Leprechaun'}
STAGE = ['A Baoa Qu', 'New Cyber Beast Force Base', 'Hong Kong', 'Photon Power Laboratory', 'Guiana Highlands', 'Nanbara Connection', 'Will Wipps', 'Small Baam', 'Kilimanjaro', 'Lantau Island', 'Gate of Zedan', 'Central Control Center', 'Anaheim']
MAP = STAGE[:12]+[None, 'Anaheim', 'Current Location']         # i_tp_NN (12 absent)
BNP = {0: STAGE[0], 1: 'New Cyber Beast\nForce Base', 2: STAGE[2], 3: 'Photon Power\nLaboratory', 4: STAGE[4], 5: 'Nanbara\nConnection', 6: STAGE[6], 7: STAGE[7], 8: STAGE[8], 9: 'Central\nControl Center', 10: STAGE[10], 11: STAGE[9], 12: 'Anaheim', 13: 'Anaheim (A)', 14: 'Anaheim (B)'}
PLACE = {0: 'Briefing', 1: 'New Cyber Beast\nForce Base', 4: 'Central Control Center\nCore', 5: 'Small Baam\nPalace', 6: 'Jupiter Orbit', 10: 'Will Wipps', 11: 'Gran Garan', 12: 'Hong Kong\nHarbor', 13: 'Audhumla\nBridge',
 14: 'Audhumla\nCorridor', 15: 'Audhumla\nDeck', 16: 'Hong Kong', 18: "Wong Yunfat's\nResidence", 19: 'Lantau Island', 21: 'Underground\nFacility', 22: 'Guiana Highlands', 23: 'Photon Power\nLaboratory', 24: 'Nanbara\nConnection',
 25: 'Guard Daimovic', 26: 'Daimovic', 27: 'Argama', 28: 'Argama\nBridge', 29: 'Argama\nDeck', 30: 'Kilimanjaro\nBase', 31: 'Kilimanjaro', 32: 'Shelter\nUnderground Command', 33: 'Ruins', 34: 'Internment\nCamp',
 35: 'New Cyber Beast\nForce Base - Deck', 36: 'Von Braun City', 37: 'Anaheim\nResearch Facility', 38: 'Dogosse Giar', 39: 'Gwadan', 40: 'Gate of Zedan', 44: 'Daimovic', 46: 'Jupitris\nBridge', 47: 'Yoma Island', 48: 'Muge Space', 50: 'Undersea\nCastle', 52: 'Daimovic\nBridge'}
PLACE.update({k: PLACE[v] for k, v in {2: 1, 3: 1, 7: 6, 8: 6, 9: 6, 17: 16, 20: 19, 41: 22, 42: 23, 45: 44, 53: 19}.items()})   # same title over another background
UNITS = ['Gundam', 'G-3 Gundam', 'Gundam Mk-II', 'Zeta Gundam', 'Hyaku Shiki', 'ν Gundam', 'God Gundam', 'Wing Gundam\nZero Custom', 'Dunbine', 'Billbine', 'Mazinger Z', 'Great\nMazinger', 'Getter 1', 'Getter\nDragon', 'Combattler V', 'Daitarn 3', 'Daimos', 'Dancougar', 'Raideen', 'Flickerei Geist']
STAFF = {0: [('Producer', ['Soichiro Morizumi']), ('Director', ['Katsumi Marunaga'])],
 1: [('Main Planner', ['Koji Asuna']), ('Planners', ['Tomio Kawakami', 'Katsuyuki Nishikawa', 'Hiroki Yoshioka', 'Susumu Nakamoto'])],
 2: [('Original Character Design', ['Sachiko Kono (Ray-Up)']), ('Original Robot Design', ['Kazue Saito'])],
 3: [('Original Scenario Concept', ['Katsumi Marunaga']), ('Scenario', ['Tomio Kawakami']), ('Scenario Supervisor', ['Soichiro Morizumi'])],
 4: [('Main Programmer', ['Osamu Matsuki']), ('Programmers', ['Hiroyuki Kudo', 'Tsuyoshi Sasaki', 'Kazunari Miyamoto'])],
 5: [('Main Designers', ['Shuichi Muramoto', 'Katsumi Kawagoe']), ('Designers', ['Hideki Fujii', 'Koichiro Yamamoto', 'Sanshiro Miyazaki'])],
 6: [('Designers', ['Kimihiro Ozaki', 'Kiyoko Takeda', 'Hiromi Sugimoto', 'Shigeo Endo', 'Tadami Urakami', 'Mutsumi Oda'])],
 7: [('Composers', ['Katsuhiro Hayashi', 'Koichi Namiki', 'Norihiko Togashi'])],
 8: [('Sales Staff', ['Toshihiro Nada', 'Atsushi Yamazaki', 'Yoshifumi Kanesaka', 'Yutaka Watanabe', 'Momoko Suzuki'])],
 9: [('Publicity Staff', ['Yoshifumi Matsuda', 'Chikae Kimura', 'Takashi Watanabe', 'Mami Furuta']), ('Support Staff', ['Yuta Kadohara'])],
 10: [('Debug Staff', ['Yoshiro Kita', 'Masahiko Ishikawa', 'Taichi Nunome', 'Takayuki Inami', 'Kenji Tamura', 'Takeshi Otabe'])],
 11: [('Debug Staff', ['Masaru Ueno', 'Ryuichi Sakamoto', 'Takayuki Kano', 'Satoru Yamamoto', 'Takeshi Odera'])],
 12: [('Production Cooperation', ['Arts Pro Co., Ltd.', 'Studio Stat Ltd.', 'Mulus Co., Ltd.', 'Ray-Up Co., Ltd.'])],
 13: [('Special Thanks', ['Super Robot Wars', 'Committee'])], 14: [('Production Coordination', ['Kenji Takenaka', 'Katsuhiro Suzuki'])],
 15: [('Executive Producers', ['Yukimasa Sugiura', 'Tsuchita Goga'])]}
CAST = {'ca12n00': ('Ariel Org', 'Yumiko Kobayashi'), 'ca11n00': ('Akira Hibiki', 'Akira Kamiya'), 'ca10n00': ('Kazuya Ryuzaki', 'Akira Kamiya'), 'ca09n00': ('Hyoma Aoi', 'Yuji Mitsuya'), 'ca08n00': ('Ryoma Nagare', 'Akira Kamiya'),
 'ca07n01': ('Tetsuya Tsurugi', 'Keiichi Noda'), 'ca07n00': ('Koji Kabuto', 'Hiroya Ishimaru'), 'ca06n01': ('Cham Huau', 'Maria Kawamura'), 'ca06n00': ('Shou Zama', 'Shigeru Nakahara'), 'ca05n00': ('Banjo Haran', 'Hirotaka Suzuoki'),
 'ca04n00': ('Heero Yuy', 'Hikaru Midorikawa'), 'ca03n01': ('Master Asia', 'Yosuke Akimoto'), 'ca03n00': ('Domon Kasshu', 'Tomokazu Seki'), 'ca02n01': ('Quattro Bajeena', 'Shuichi Ikeda'), 'ca02n00': ('Kamille Bidan', 'Nobuo Tobita'),
 'ca01n00': ('Amuro Ray', 'Toru Furuya'), 'ca00n00': ('Shinobu Fujiwara', 'Kazuki Yao')}
PROLOGUE = """Universal Century 00XX.
The Principality of Zeon, seeking independence for
the people of space, declared war on the
Earth Federation. It became the One Year War.

With the fall of A Baoa Qu, the fighting
between the Federation and Zeon came to an end.
Peace returned to space, and the scars of war
should have healed with the medicine called recovery.
But a recovery policy that put Earth first only bred
new discord between Spacenoids and Earthnoids.

Tension ran high once more between them.
The Earth Federation government struck first,
reorganizing its military and forming OZ.
Sensing the danger, the colonies sent
five Gundams to Earth with boys at their controls.
The battle laid bare the government's corruption,
and the Earth Federation government collapsed.

Right after that, Earth faced the threat of invasion.
From beneath it came the Yoma Empire, the Mycenae
Empire and other vast underground powers.
From above, the Muge Zorbados Empire closed in.

In place of a government that was one in name only,
it was the Super Robots who saved the day.

In time, the chaos died down.

But a new crisis soon arrived.
The Baam, who had lost their home planet
and wandered through space, asked to settle on Earth.
Someone sabotaged the talks, and they ended in
the worst way possible: with war between
Earth and the Baam.

To strike back, the new government poured its strength
into its military, and a cursed giant was born: the Titans.
It would only invite new disaster.

In the last days of the One Year War, as battle raged
at the space fortress A Baoa Qu, a certain plan
was under way on the Moon. No one knew of it.
Its name: "Project Idealants."

"Those who rule must be humans beyond humanity."

Nor did anyone know the meaning of those words,
written at the very start of the plan.""".split('\n')
# command charts: (input, move) per bar, then special / regiment trigger / regiment shoot
BR, VU, BS = ('□', 'Beam Rifle'), ('△', 'Vulcan'), ('○', 'Beam Saber'); S20 = ' (20 Spirit)'
CC = {
 0: ([BR, VU, BS, ('Charge △', 'Hyper Bazooka')], 'Newtype Snipe', 'Beam Javelin Throw', 'Beam Rifle'),
 1: ([('□', 'Hyper Bazooka'), ('□', 'Bazooka (Enhanced Blast)'), VU, BS], 'Hyper Bazooka Barrage', 'Hyper Bazooka', 'Vulcan'),
 2: ([BR, VU, BS, ('Charge △', 'Hyper Bazooka')], 'Scatter Bazooka', 'Hyper Bazooka', 'Beam Rifle'),
 3: ([BR, VU, BS, ('Charge △', 'Grenade Launcher'), ('Charge ○', 'Long Beam Saber')], 'Hyper Mega Launcher', 'Beam Rifle', 'Grenade Launcher'),
 4: ([BR, VU, BS, ('Charge △', 'Clay Bazooka')], 'Newtype Snipe', 'Clay Bazooka', 'Beam Rifle'),
 5: ([BR, VU, BS, ('Charge △', 'New Hyper Bazooka'), ('Charge □', 'Fin Funnels (30 Spirit)')], 'Fin Funnel Concentrated Fire', 'Beam Rifle', 'Beam Rifle'),
 6: ([('□', 'Vulcan'), ('△', 'God Slash'), ('○·○·○', 'Punch Combo'), ('After Punch Combo ○·○·○', 'Kick Combo'), ('After Punch Combo △·△·△', 'Slash Combo'), ('After Kick Combo ○', 'Erupting God Finger'), ('After Slash Combo △', 'God Slash Typhoon')], 'Sekiha Tenkyoken', 'Erupting God Finger', 'Erupting God Finger (Backup: Vulcan)'),
 7: ([('□', 'Twin Buster Rifle'), ('', '(Single Shot)'), ('△', 'Machine Cannon'), BS, ('Charge □', 'Twin Buster Rifle'), ('', '(Double Shot)'+S20), ('Charge ○', 'Dash Saber')], 'Twin Buster Rifle: Maximum Output', 'Twin Buster Rifle (Single)', 'Machine Cannon'),
 8: ([('□', 'Aura Shot'), ('△', 'Wire Claw'), ('○·○·○', 'Aura Sword Combo'), ('○·△·△', 'Aura Sword Combo'), ('Charge □', 'Aura Shoot'), ('Charge △', 'Aura Slash')], 'Hyper Aura Slash', 'Aura Shot', 'Aura Shot'),
 9: ([('□', 'Aura Sword Rifle'), ('△', 'Wire Claw'), ('○·○·○', 'Aura Sword Combo'), ('Charge □', 'Aura Cannon'), ('Charge △', 'Aura Slash'), ('Charge ○·○', 'Aura Beam Sword Combo')], 'Hyper Aura Slash', 'Aura Sword Rifle', 'Aura Cannon'),
 10: ([('□', 'Rocket Punch (Left)'), ('△', 'Photon Power Beam'), ('○', 'Rocket Punch (Right)'), ('□+○', 'Double Rocket Punch'), ('Hold □', 'Iron Cutter (Left)'), ('Hold ○', 'Iron Cutter (Right)'), ('Hold □+○', 'Double Iron Cutter'), ('Charge △', 'Missile Punch'), ('While armless: ○ or □', 'Drill Missile')], 'Giant Pinwheel Rocket Punch', 'Breast Fire', 'Breast Fire'),
 11: ([('□', 'Atomic Punch'), ('△', 'Great Boomerang'), ('○·○', 'Mazinger Blade Combo'), ('Hold □', 'Drill Pressure Punch'), ('Charge △', 'Thunder Break'+S20), ('Charge ○', 'Breast Burn'+S20)], 'Thunder Blade', 'Double Thunder Break', 'Breast Burn'),
 12: ([('□', 'Tomahawk Boomerang (Vertical)'), ('△', 'Getter Beam'), ('○·○', 'Tomahawk Combo'), ('Hold ○', 'Tomahawk Boomerang (Horizontal)'), ('○·Hold ○', 'Combo Tomahawk Boomerang')], 'Missile Machine Gun', 'Getter Beam', 'Getter Beam'),
 13: ([('□', 'Double Tomahawk Boomerang (Vertical)'), ('△', 'Getter Beam'), ('○·○·○·○', 'Double Tomahawk Combo'), ('Hold ○', 'Double Tomahawk Boomerang (Horiz.)'), ('○·Hold ○', 'Combo Double Tomahawk Boomerang')], 'Shine Spark', 'Getter Beam', 'Getter Beam'),
 14: ([('□ (Hold)', 'Super Electromagnetic Yo-Yo'), ('△', 'Magne Claw'), ('○·○', 'Twin Lancer Combo'), ('○·△', 'Twin Lancer Combo'), ('Charge △', 'Big Blast'), ('Charge ○', 'Atomic Burner')], 'Super Electromagnetic Spin', 'V Laser', 'V Laser'),
 15: ([('□', 'Daitarn Missile'), ('△', 'Daitarn Snapper'), ('○', 'Daitarn Zanber'), ('Charge □', 'Daitarn Web'), ('Charge △', 'Daitarn Javelin'), ('Charge ○', 'Spinning Zanber Slash')], 'Sun Attack', 'Big Web', 'Daitarn Missile'),
 16: ([('□', 'Daimogan'), ('△', 'Snake Lock'), ('○·○·○', 'Karate Combo'), ('○·△', 'Karate Combo'), ('Charge □', 'Five Shooter'), ('Charge △', 'Ice Pillar Breaker'), ('Charge ○·○·○', 'Three-Dragon Staff Combo'), ('After ○·△: △', 'Flying Side Kick (15 Spirit)')], 'Reppu Seikenzuki', 'Snake Lock', 'Daimogan'),
 17: ([('□', 'Pulse Laser'), ('△', 'Launcher Missiles'), ('○·○', 'Iron Fist Combo'), ('Charge △', 'Dankuho Formation'+S20), ('○·○', 'Dankuken Combo'), ('○·△', 'Dankuken Combo')], 'Danku Kogaken', 'Dankuho', 'Launcher Missiles'),
 18: ([('□', 'God Missile'), ('△', 'God Boomerang'), ('○·○·○', 'Raideen Kick Combo'), ('○·△·△', 'God Breaker Combo'), ('Charge △', 'God Alpha'+S20)], 'God Bird', 'God Gogun', 'God Missile'),
 19: ([('□', 'Triple Machine Cannon'), ('□', '3-Way Machine Cannon'), ('△', 'Split Missile'), ('Tap ○ rapidly', 'Revolving Stake'), ('Charge △', 'Dash Stake'), ('Charge ○', 'Magnum Stake')], 'U.U.N.', 'Split Missile', 'Triple Machine Cannon')}
