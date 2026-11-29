<!-- story-script campaign=ishetar chapter=1 -->
# Chapter 1, Help the Caldrows: the script

**How to edit this script.** Open it in any text editor and change it as you like.

- **Reword a line:** just change the text after the speaker's name. Reworded lines are put into the game automatically.
- **Leave the little `<!-- ... -->` tag at the end of each line alone.** It is how an edit finds its line.
- **Add a note:** put a line that starts with `> NOTE:` under any line or scene (for example `> NOTE: make this sadder`).
- **Cut a line:** wrap the line in `~~strike~~`, for example `~~**Rooker:** Wonderful.~~`.
- **Not automatic:** notes, cuts, a changed speaker, new lines, new scenes and reordering are read by the PM, who handles them for you. Nothing is ever deleted or moved on its own.

Lines are in play order. The italic line under each scene name says where and when it happens. Choices show each option, then what follows it.

---
<!-- script-begins -->

# Part 1. Ishetar before the gate

## 1. The title screen <!-- scene:title -->

*The first screen, from power-on: the user's Defenders of Ishetar art, the prompt and the credit.*

**Title screen:** Press Start <!-- t:title.prompt -->

**Title screen:** By Carlos Mauricio Peredo <!-- t:title.credit -->

## 2. Miss Tibbets's save screen <!-- scene:save-screen -->

*After Press Start. She says her three lines, then asks the question and the three slots appear. Picking a filled slot, an empty slot, deleting, and copying a save in or out each have their own words.*

**Miss Tibbets:** Oh good; you're finally here! <!-- t:tibbets.intro.1 -->

**Miss Tibbets:** My name is Miss Tibbets, and I've been looking for an adventurer just like you... <!-- t:tibbets.intro.2 -->

**Miss Tibbets:** Now now, you can't expect an old woman to remember every adventurer... <!-- t:tibbets.intro.3 -->

**Miss Tibbets:** Tell me, have I sent you on a quest already? <!-- t:tibbets.ask -->

**Miss Tibbets:** Which tale shall we continue? <!-- t:tibbets.continue -->

**Miss Tibbets:** Continue / Export / Delete <!-- t:tibbets.slot-menu -->

**Miss Tibbets:** Delete Slot {n}? This cannot be undone. <!-- t:tibbets.delete-ask -->

**Miss Tibbets:** Slot {n} is empty again. <!-- t:tibbets.deleted -->

**Miss Tibbets:** Begin a new adventure in slot {n}? <!-- t:tibbets.new-ask -->

**Miss Tibbets:** Begin / Not yet <!-- t:tibbets.new-ask.choices -->

**Miss Tibbets:** I can read it. Which slot should I copy it into? <!-- t:tibbets.import-where -->

**Miss Tibbets:** Slot {n} already holds a save. Replace it? <!-- t:tibbets.import-replace -->

**Miss Tibbets:** Done. Slot {n} holds your save. <!-- t:tibbets.imported -->

**Miss Tibbets:** I couldn't read that slot, so I can't copy it out. <!-- t:tibbets.export-fail -->

**Miss Tibbets:** I can't open that slot. It is damaged. <!-- t:tibbets.load-fail -->

## 3. Choosing your hero <!-- scene:hero-choice -->

*After New Game: Miss Tibbets asks which of the heroes you are, the five portraits are labelled, and she names your pick.*

**Miss Tibbets:** Oh, a new adventurer! Which of our heroes are you? <!-- t:tibbets.hero-ask -->

**Hero labels:** Rogue / Cleric / Mage / Druid / Monk <!-- t:herochoice.labels -->

**Miss Tibbets:** A new tale begins, and {hero} shall be our protagonist! <!-- t:tibbets.picked -->

## 4. The opening: Miss Tibbets under the maple <!-- scene:opening -->

*Plays when a new game starts, after the hero is chosen, before the town appears: the maple picture with its falling leaves and Miss Tibbets telling the four opening lines.*

*A full-screen picture (maple) with narration:*

**Miss Tibbets:** Welcome to Ekkorai, a remote land overrun with demons, celestials, and fey. <!-- t:opening.1 -->

**Miss Tibbets:** The town of Ishetar clings to survival here, isolated and far from any aid. <!-- t:opening.2 -->

**Miss Tibbets:** Thankfully for Lady Rowena, a few heroes call Ishetar home. <!-- t:opening.3 -->

**Miss Tibbets:** Now then, let's begin your adventure! <!-- t:opening.4 -->

## 5. The people of Ishetar, before the gate battle <!-- scene:town-people -->

*Walk around town before the gate battle and talk to everyone: Lady Rowena at the mansion, the two gate guards, Azzana the Baker, Gertrude, the Young Boy and Young Girl, Pelor's shrine, and the other four heroes at the well (the hero you chose is the one you walk as).*

*The player is asked:*

**Choice 1:** Yes <!-- e:c1-shrine-pelor.3 -->

**Choice 2:** No <!-- e:c1-shrine-pelor.4 -->

**Lady Rowena:** Oh {hero}, nice to see you! I heard there was some trouble at the south gate. Would you mind checking it out? <!-- t:town.rowena.1 -->

**Lady Rowena:** Ishetar is a small town, but it was built in a tumultuous region. <!-- t:town.rowena.2 -->

**Lady Rowena:** For centuries, devil and celestial forces battled here. When they called a truce, it was given to the fey for 1,000 years! <!-- t:town.rowena.3 -->

**Town Guard:** Sorry {hero}, the North road isn't safe. It passes too close to the Red Vale! <!-- t:town.guard-north.1 -->

**Town Guard:** Sorry {hero}, the East road isn't safe. There are many wild creatures in the wilderness! <!-- t:town.guard-east.1 -->

**Shrine:** *You burn your offering at the shrine. You find yourself fully rested.* <!-- t:town.shrine.rest -->

**Shrine:** Would you like to record your progress for the bards? <!-- t:town.shrine.ask -->

**Shrine:** Overwrite {hero}'s tale in Slot {n}? <!-- t:town.shrine.overwrite -->

**Shrine:** *Your progress has been recorded by the bards.* <!-- t:town.shrine.saved -->

**Shrine:** *The bards seem distracted. Your progress could not be recorded.* <!-- t:town.shrine.save-fail -->

**Azzana:** Did you see Thump this morning? He paints the Fall colors on all the leaves, you know! <!-- t:town.baker.1 -->

**Gertrude:** Winter's coming and no supply ships from the Empire... we'll have to rely on each other, as always. <!-- t:town.gertrude.1 -->

**Young Boy:** Wow, are you one of the heroes? I heard you can beat up demons! <!-- t:town.boy.1 -->

**Young Girl:** Mama says Gatekeeper's Remembrance Day is almost here. We have to leave offerings for the departed! <!-- t:town.girl.1 -->

**Vicas:** I sure hope this is just a social call...don't tell me you've been in a scrap without me! <!-- t:town.hero.vicas -->

**Rooker:** Hey! I'm busy pondering the arcane...don't distract me! <!-- t:town.hero.rooker -->

**Lyra:** The light of the Dawnfather truly spoils us on this fine Autumn day! <!-- t:town.hero.lyra -->

**Azrael:** Is today a nappin' kinda day, or a stabbin' kinda day? <!-- t:town.hero.azrael -->

**Thump:** I hope you've brought a few acorns. The chipmunks are cranky after last time... <!-- t:town.hero.thump -->

## 6. Hrothgar at the smithy <!-- scene:hrothgar -->

*Talk to Hrothgar at his smithy, from the very start. His menu follows: Guide, Manage Equipment (the blacksmith) and Close.*

*The player is asked:*

**Choice 1:** Party <!-- e:c1-hrothgar.2 -->

**Choice 2:** Inventory <!-- e:c1-hrothgar.3 -->

**Choice 3:** Guide <!-- e:c1-hrothgar.4 -->

**Choice 4:** Manage Equipment <!-- e:c1-hrothgar.5 -->

**Choice 5:** Close <!-- e:c1-hrothgar.6 -->

*If the player picks choice 5:*

**Hrothgar:** I may be an old veteran, but I can still help you learn combat tactics! <!-- t:town.hrothgar.1 -->

**Hrothgar:** And be sure to bring me any equipment you find. I can help you attune to it. <!-- t:town.hrothgar.2 -->

**Hrothgar:** Now get out there and show those demons what ya got! <!-- t:town.hrothgar.bye -->

## 7. Sombra at the library <!-- scene:sombra -->

*Talk to Sombra at the library beside the mansion, from the very start and before the gate battle. Her menu follows: Relearn and Close. (After the gate battle she has new lines: see below.)*

*The player is asked:*

**Choice 1:** Party <!-- e:c1-sombra-pre.2 -->

**Choice 2:** Inventory <!-- e:c1-sombra-pre.3 -->

**Choice 3:** Guide <!-- e:c1-sombra-pre.4 -->

**Choice 4:** Relearn <!-- e:c1-sombra-pre.5 -->

**Choice 5:** Close <!-- e:c1-sombra-pre.6 -->

**Sombra:** Ishetar is a great place to study magic. I can help you understand your special abilities. <!-- t:town.sombra.1 -->

**Sombra:** I can also help you recall any you might have forgotten! <!-- t:town.sombra.2 -->

## 8. The field menu <!-- scene:menus -->

*Press Start while walking around town.*

**Menu:** Party / Inventory / Guide / Settings / Close <!-- t:menu.field -->

## 9. Signs around town <!-- scene:signs -->

*Optional. Read the signs outside Dirty Gerty's, the forge and the library.*

**Sign:** Dirty Gerty's. Everyone welcome. <!-- e:c1-sign-gerty.1 -->

**Sign:** The forge. <!-- e:c1-sign-forge.1 -->

**Sign:** The mage academy's library. Return your books. <!-- e:c1-sign-library.1 -->

# Part 2. The South Gate

## 10. The alarm and the South Gate battle <!-- scene:alarm -->

*Walk south onto the South Gate. Two unnamed voices shout, the party is moved outside the gate, the narrator sets the scene, and the gate battle (1A) begins.*

**Narration:** To Arms! Monsters at the South Gate! <!-- d:c1-gate-alarm.1 -->

**Narration:** They're chasing someone! Quick, somebody help her! <!-- d:c1-gate-alarm.2 -->

**Narration:** Our heroes step outside to find vicious devils bearing down on a young woman. <!-- d:c1-gate-intro.1 -->

**Narration:** The guards marshal their forces, but our heroes are faster. <!-- d:c1-gate-intro.2 -->

**Narration:** Roll for Initiative! <!-- d:c1-gate-intro.3 -->

## 11. After the gate battle: Meris <!-- scene:gate-after -->

*Right after the gate battle is won. The heroes line up, Meris thanks them and hurries north into Ishetar, and the party is back at the South Gate. The town now has its new lines (next scenes); the north gate opens.*

**Narration:** The last devil falls. The townspeople cheer. <!-- d:c1-gate-win.1 -->

**Meris:** Thank you so much for rescuing me and Ellie. <!-- d:c1-gate-meris.1 -->

**Meris:** Please, I desperately need to speak to Lady Rowena! <!-- d:c1-gate-meris.2 -->

# Part 3. Ishetar after the gate (Chapter 1A)

## 12. The people of Ishetar, after the gate battle <!-- scene:gate-town -->

*Talk to everyone in town once the gate battle is won: Lady Rowena and Meris at the mansion, the guards, Azzana, Gertrude, the Young Boy and Young Girl, and the four other heroes at the well. The north gate guard now stands aside.*

**Lady Rowena:** Ishetar is a safe haven for everyone. We have to help poor Meris and her family. <!-- d:c1-gate-rowena.1 -->

**Lady Rowena:** Please, travel to the North Gate and see what you can do. <!-- d:c1-gate-rowena.2 -->

**Lady Rowena:** Don't forget to burn an offering, and talk to Hrothgar if you need combat advice. <!-- d:c1-gate-rowena.3 -->

**Meris:** I was so foolish to come alone. But I had to find help for my family. <!-- d:c1-gate-meris-town.1 -->

**Meris:** My husband took our oldest to pay respects at Old Quetzi's Shrine. <!-- d:c1-gate-meris-town.2 -->

**Meris:** But they should have been home two days ago... <!-- d:c1-gate-meris-town.3 -->

**Town Guard:** Lady Rowena said you'd be going on a rescue mission. You're so brave! <!-- d:c1-gate-guard-north.1 -->

**Town Guard:** I recommend taking the old hunting paths. The cliffs are full of harpies this time of year! <!-- d:c1-gate-guard-north.2 -->

**Town Guard:** Steer clear of the Red Vale though. It's much too dangerous! <!-- d:c1-gate-guard-north.3 -->

**Town Guard:** The south gate is secure again, thanks to you. <!-- d:c1-gate-guard-east.1 -->

**Town Guard:** But I wonder... where did those creatures come from? <!-- d:c1-gate-guard-east.2 -->

**Azzana:** He may be surly, but Vicas is the best medic I've ever seen. <!-- d:c1-gate-baker.1 -->

**Azzana:** We're so lucky he chose to make Ishetar home. <!-- d:c1-gate-baker.2 -->

**Gertrude:** Oh, what a terrible fright! And that young lady had a little one with her! <!-- d:c1-gate-gertrude.1 -->

**Gertrude:** She'll be in need of one of Miss Lyra's special cups of tea! <!-- d:c1-gate-gertrude.2 -->

**Young Boy:** Did you really fight those monsters?! Wow! <!-- d:c1-gate-boy.1 -->

**Young Boy:** I bet Azrael got em all by himself! I hear their daggers are invisible! <!-- d:c1-gate-boy.2 -->

**Young Girl:** When I grow up, I want to learn magic! <!-- d:c1-gate-girl.1 -->

**Young Girl:** But maybe not from Rooker... he's kind of scary! <!-- d:c1-gate-girl.2 -->

**Vicas:** We were lucky. That young lady and her baby could have been killed. <!-- d:c1-gate-hero-vicas.1 -->

**Rooker:** Fascinating creatures...I wonder what drew them here. <!-- d:c1-gate-hero-rooker.1 -->

**Lyra:** Light can heal or it can blind. Those devils learned the difference. <!-- d:c1-gate-hero-lyra.1 -->

**Azrael:** Heh. That was a good warm-up. When's the real fight? <!-- d:c1-gate-hero-azrael.1 -->

**Thump:** The spirits are uneasy. Something feels very wrong... <!-- d:c1-gate-hero-thump.1 -->

## 13. Sombra, after the gate battle <!-- scene:gate-sombra -->

*Talk to Sombra at the library after the gate battle, until Quetzi is back in Ishetar. Her menu follows: Relearn and Close.*

**Sombra:** Devils. At the gate. I admit to being curious, but not this close... <!-- d:c1-gate-sombra.1 -->

*The player is asked:*

**Choice 1:** Party <!-- e:c1-sombra-gate.2 -->

**Choice 2:** Inventory <!-- e:c1-sombra-gate.3 -->

**Choice 3:** Guide <!-- e:c1-sombra-gate.4 -->

**Choice 4:** Relearn <!-- e:c1-sombra-gate.5 -->

**Choice 5:** Close <!-- e:c1-sombra-gate.6 -->

# Part 4. The Hunting Paths and Quetzi's Shrine (Chapter 1A)

## 14. The world map: Ishetar and the Red Vale <!-- scene:world-map -->

*Out the north gate onto the world map. Walking back onto Ishetar's marker shows the village lines and returns to the north gate; the Red Vale pass at the top turns the party back.*

**Narration:** The village of Ishetar lies ahead. <!-- d:c1-world-ishetar.1 -->

**Narration:** Smoke rises gently from the chimneys. Home. <!-- d:c1-world-ishetar.2 -->

**Narration:** This pass leads to the Red Vale. It's much too dangerous! <!-- d:c1-world-redvale.1 -->

## 15. The ogres on the Hunting Paths <!-- scene:ogres -->

*Walk the trail north from Ishetar to the neck of the Hunting Paths. The ogres stop the party and the ogre battle begins; it ends with the way forward clear, and the marker afterwards says the path is safe.*

**Narration:** These old hunting trails are well worn. <!-- d:c1-world-paths.1 -->

**Narration:** But that doesn't mean they're safe... <!-- d:c1-world-paths.2 -->

**Narration:** A band of ogres has made camp on the hunting paths. <!-- d:c1-ogres-intro.1 -->

**Narration:** Two massive brutes guard the front, clubs at the ready. <!-- d:c1-ogres-intro.2 -->

**Narration:** Behind them, hunters with crossbows take aim while shamans mutter arcane words. <!-- d:c1-ogres-intro.3 -->

**Narration:** Roll for Initiative! <!-- d:c1-ogres-intro.4 -->

**Narration:** The way forward lies clear once again. <!-- d:c1-ogres-win.1 -->

**Narration:** The path is now safe, thanks to you! <!-- d:c1-world-paths-cleared.1 -->

## 16. The sealed cave <!-- scene:den-sealed -->

*Walk to the cave mouth on the world map before Sombra has named the hounds' cave.*

**Narration:** A powerful stench of fire and brimstone permeates this cave. <!-- d:c1-den-sealed.1 -->

## 17. The Old Maple Tree, before the ritual <!-- scene:maple-sealed -->

*Talk to the maple marker on the world map before the hounds' hearts are won (or after the chapter is done).*

**Narration:** A quiet place where an ancient maple tree stands, its trunk wider than a house. <!-- d:c1-maple-quiet.1 -->

**Narration:** Thump visits often, and tends to the spirits here. It is peaceful here. <!-- d:c1-maple-quiet.2 -->

## 18. Quetzi's Shrine <!-- scene:shrine -->

*Walk to the shrine on the world map. The arrival lines play first. The five heroes speak, Vessan answers, and the shrine battle begins; after the win the family speaks. This ends Chapter 1A. Afterwards the shrine says the shrine is cleansed.*

**Narration:** You arrive at the ancient shrine on the coastal cliff. <!-- d:c1-world-shrine.1 -->

**Narration:** It is a sacred place, but something feels terribly wrong... <!-- d:c1-world-shrine.2 -->

**Lyra:** There's a divine presence here. But it feels...corrupted. Profane, even. <!-- d:c1-shrine-intro.1 -->

**Thump:** I can feel a spirit. A powerful one. But she's fading! <!-- d:c1-shrine-intro.2 -->

**Vicas:** Look! Civilians! That must be Meris's family. <!-- d:c1-shrine-intro.3 -->

**Azrael:** This is dredging up some painful memories... <!-- d:c1-shrine-intro.4 -->

**Rooker:** Look at those runes on the shrine. We need to act fast! <!-- d:c1-shrine-intro.5 -->

**Vessan:** Three hundred years I have waited. Three hundred years of silence, of solitude, of unwavering faith... <!-- d:c1-shrine-intro.6 -->

**Vessan:** And now you come to undo it all? Very well. Let us see if your conviction burns as brightly as mine. <!-- d:c1-shrine-intro.7 -->

**Narration:** Roll for Initiative! <!-- d:c1-shrine-intro.8 -->

**Narration:** Vessan is defeated, and the spirits begin to settle. <!-- d:c1-shrine-win.1 -->

**Narration:** You touch Quetzi, but her scales are colder than the oncoming winter. <!-- d:c1-shrine-win.2 -->

**Mickell:** She saved me and poppa. <!-- d:c1-shrine-win.3 -->

**Mickell:** We came to burn her an offering. She kept Vessan from hurting us. <!-- d:c1-shrine-win.4 -->

**Dalrick:** We owe her, and you all, everything. <!-- d:c1-shrine-win.5 -->

**Dalrick:** We've got to get her back to Ishetar, and fast! <!-- d:c1-shrine-win.6 -->

**Narration:** The Shrine has been cleansed, thanks to you. <!-- d:c1-shrine-cleared.1 -->

# Part 5. Quetzi is back in Ishetar (Chapter 1B)

## 19. The town with Quetzi in the bakery <!-- scene:quetzi-town -->

*Back in Ishetar after Quetzi's Shrine. Lady Rowena and the four heroes at the well talk about Quetzi.*

**Lady Rowena:** Dalrick and Mickell are recovering well. Meris is so grateful. Thank you. <!-- d:c1-quetzi-rowena.1 -->

**Lady Rowena:** Quetzi is another story. Azzana has her heating up in the bakery. <!-- d:c1-quetzi-rowena.2 -->

**Vicas:** I'm no mage, but I know how bodies work. We can definitely do something for her. <!-- d:c1-quetzi-hero-vicas.1 -->

**Rooker:** She's inherently magical. Fixing her should be an academic endeavor... <!-- d:c1-quetzi-hero-rooker.1 -->

**Lyra:** By the Sunset, we all heal. I'm sure we can do something for Quetzi. <!-- d:c1-quetzi-hero-lyra.1 -->

**Azrael:** A blade that cuts to the soul? Just call me Scalp-real. <!-- d:c1-quetzi-hero-azrael.1 -->

**Thump:** She's a spirit at heart. We should get her to the Old Maple Tree as soon as possible. <!-- d:c1-quetzi-hero-thump.1 -->

## 20. Sombra and the hounds' hearts <!-- scene:quetzi-sombra -->

*Talk to Sombra once Quetzi is back in Ishetar. She names the hellhounds' cave, which opens it. Her menu follows.*

*Only if: not: Sombra has named the hellhounds' cave.*

**Sombra:** A corrupted celestial? And they tried to kill Quetzi? <!-- d:c1-quetzi-sombra.1 -->

**Sombra:** I don't like this one bit. I'll search our ancient tomes and see if I can help somehow... <!-- d:c1-quetzi-sombra.2 -->

**Sombra:** That cave that reeks of brimstone? Hellhounds. Their hearts burn hot enough to fuel the ritual. <!-- d:c1-quetzi-sombra.3 -->

*The player is asked:*

**Choice 1:** Party <!-- e:c1-sombra-quetzi.2 -->

**Choice 2:** Inventory <!-- e:c1-sombra-quetzi.3 -->

**Choice 3:** Guide <!-- e:c1-sombra-quetzi.4 -->

**Choice 4:** Relearn <!-- e:c1-sombra-quetzi.5 -->

**Choice 5:** Close <!-- e:c1-sombra-quetzi.6 -->

## 21. The Hellhound Den <!-- scene:den -->

*Walk to the cave mouth on the world map after Sombra's word. The wilderness growls, the heroes speak, and the den battle begins; the heroes take the hounds' hearts. Afterwards the cave says the path is safe.*

**Wilderness:** ...growl... <!-- d:c1-den-enter.1 -->

**Wilderness:** Something large is hunting you. No, somethings! <!-- d:c1-den-enter.2 -->

**Vicas:** We've got a family waiting on us. Let's not do anything too crazy. <!-- d:c1-den-intro.1 -->

**Thump:** These beasts don't belong this close to Ishetar. <!-- d:c1-den-intro.2 -->

**Azrael:** If we leave them, they'll just cause trouble later. <!-- d:c1-den-intro.3 -->

**Rooker:** Monster parts are powerful spell components... <!-- d:c1-den-intro.4 -->

**Lyra:** Then let's do this. By the book. No mistakes. <!-- d:c1-den-intro.5 -->

**Narration:** Roll for Initiative! <!-- d:c1-den-intro.6 -->

**Narration:** The monsters are felled, and all is quiet once more... <!-- d:c1-den-win.1 -->

**Narration:** The heroes take the hounds' hearts. <!-- d:c1-den-win.2 -->

**Narration:** The path is now safe, thanks to you! <!-- d:c1-den-cleared.1 -->

## 22. The Old Maple Tree: the ritual <!-- scene:maple -->

*Talk to the maple marker on the world map once the hearts are won. The ritual, the shadows rise, and the maple battle begins; after the win Quetzi wakes and the party is back inside Ishetar's east gate. This ends Chapter 1.*

**Narration:** Our heroes place Quetzi amidst the roots of the ancient Maple Tree, the hounds' hearts burning around her... <!-- d:c1-maple-ritual.1 -->

**Narration:** Rooker attunes the leylines and opens the world's Arcana... <!-- d:c1-maple-ritual.2 -->

**Narration:** Thump calms the restless spirits and borrows their power... <!-- d:c1-maple-ritual.3 -->

**Narration:** Lyra channels Quetzi's natural divinity... <!-- d:c1-maple-ritual.4 -->

**Narration:** Vicas uses his knowledge of anatomy to guide Azrael's hand... <!-- d:c1-maple-ritual.5 -->

**Narration:** Azrael uses his psychic blades to cut to Quetzi's soul... <!-- d:c1-maple-ritual.6 -->

**Narration:** As the ritual comes to a close, our heroes wait with bated breath... <!-- d:c1-maple-ritual.7 -->

**Narration:** ...and the shadows that cling to Quetzi rise up! <!-- d:c1-maple-ritual.8 -->

**Narration:** Roll for Initiative! <!-- d:c1-maple-ritual.9 -->

**Narration:** The shadows dissipate, and Quetzi stirs... <!-- d:c1-maple-win.1 -->

**Thump:** Her spirit! It stirs anew... <!-- d:c1-maple-win.2 -->

**Vicas:** We did it? This is unprecedented... <!-- d:c1-maple-win.3 -->

**Rooker:** Exactly! Wait until the Red Mantle hears about this. Talk about uncharted territory... <!-- d:c1-maple-win.4 -->

**Azrael:** I wasn't nervous or anything. Unprecedented? C'mon, I do this kinda thing all the time! <!-- d:c1-maple-win.5 -->

**Lyra:** You know Azrael, the gap between confidence and faith is razor thin... <!-- d:c1-maple-win.6 -->

**Quetzi:** *cough cough*. Thank you heroes. I'm so lucky you came when you did. <!-- d:c1-maple-win.7 -->

**Quetzi:** There are dark omens on the horizon. The portents bring me awful visions... <!-- d:c1-maple-win.8 -->

**Quetzi:** *shiver*. I need warmth. Back to that kind baker I think. <!-- d:c1-maple-win.9 -->

**Quetzi:** When I recover, we'll see to how I can repay you. I, and the celestials that still linger here, owe you a great boon... <!-- d:c1-maple-win.10 -->

# Part 6. Ishetar at the end of Chapter 1

## 23. The people of Ishetar, at the end of the chapter <!-- scene:end-town -->

*Talk to everyone in town after the maple battle: Lady Rowena, the guards, Azzana, Gertrude, the Young Boy and Young Girl.*

**Lady Rowena:** Rest now, heroes. You've earned it. But I sense this is only the beginning... <!-- d:c1-end-rowena.1 -->

**Town Guard:** First the devils, then those hellhounds... Ishetar is lucky to have you. <!-- d:c1-end-guard-north.1 -->

**Town Guard:** But I hear our neighbors in the Red Vale are overrun with undead. <!-- d:c1-end-guard-north.2 -->

**Town Guard:** The path to the Old Maple Tree should be safe. <!-- d:c1-end-guard-east.1 -->

**Town Guard:** We're all so grateful Master Thump tends to the spirits there. <!-- d:c1-end-guard-east.2 -->

**Azzana:** Heroes! The whole town is talking about your deeds! <!-- d:c1-end-baker.1 -->

**Azzana:** Free bread for you, anytime. You've more than earned it. <!-- d:c1-end-baker.2 -->

**Gertrude:** Oh my stars, you saved Meris AND her family! <!-- d:c1-end-gertrude.1 -->

**Gertrude:** And cleared those awful beasts from the roads! Bless you, truly. <!-- d:c1-end-gertrude.2 -->

**Young Boy:** You fought HELLHOUNDS?! Real actual hellhounds?! <!-- d:c1-end-boy.1 -->

**Young Boy:** I'm gonna tell EVERYONE! You're the coolest heroes ever! <!-- d:c1-end-boy.2 -->

**Young Girl:** Meris told me you saved her whole family! <!-- d:c1-end-girl.1 -->

**Young Girl:** And a dragon too! Well... a little dragon. She's so pretty! <!-- d:c1-end-girl.2 -->

## 24. Pelor's shrine, at the end of the chapter <!-- scene:end-shrine -->

*Talk to Pelor's shrine after the maple battle. The party rests; the same save question follows.*

**Narration:** *The flame burns bright. You sense the gods are pleased with your heroism.* <!-- d:c1-end-shrine.1 -->

*The player is asked:*

**Choice 1:** Yes <!-- e:c1-shrine-flame.2 -->

**Choice 2:** No <!-- e:c1-shrine-flame.3 -->

## 25. Sombra, at the end of the chapter <!-- scene:end-sombra -->

*Talk to Sombra after the maple battle. Her menu follows.*

*The player is asked:*

**Choice 1:** Party <!-- e:c1-sombra-end.2 -->

**Choice 2:** Inventory <!-- e:c1-sombra-end.3 -->

**Choice 3:** Guide <!-- e:c1-sombra-end.4 -->

**Choice 4:** Relearn <!-- e:c1-sombra-end.5 -->

**Choice 5:** Close <!-- e:c1-sombra-end.6 -->
