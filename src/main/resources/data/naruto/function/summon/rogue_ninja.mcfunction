# Summons Rogue Ninja, a boss for the Naruto pack's unlock loop.
summon minecraft:pillager ~ ~ ~ {Tags:["naruto_rogue_ninja","animecombat_boss"],PersistenceRequired:1b,CustomName:{text:"Rogue Ninja",color:"gold",bold:true},CustomNameVisible:1b,Health:120f,attributes:[{id:"minecraft:max_health",base:120}]}
tellraw @s {text:"Rogue Ninja has appeared!",color:"gold"}
