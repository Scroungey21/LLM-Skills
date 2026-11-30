# Decisions Log - {{NAME}}
Cheap-to-reverse choices are decided by the agent and logged here. Expensive ones are asked first.
Format:  D-### | decision | reason | reversible? | edge cases it covers
Exceptions: a file that breaks the minimal-code rules, or a script that builds level geometry, gets a row here (the file, the rule, why). Name the row (D-###) in that file's header.

D-001  Engine = Godot {{GODOT}}, GDScript.   Reason: no build step, easiest for beginners and agents.   Reversible: no.
