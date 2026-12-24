---
name: scheduled-tasks
description: "Lessons for tasks that run on a schedule without anyone watching. Load before you create, change or judge a cloud scheduled task (routine), a scheduled CI job or a timer in a session, and before you say that one works."
---

# Scheduled tasks

Learned from a cloud task that showed three runs as succeeded while none of them opened a single web page (2026-12-24).

1. **Succeeded means the session ended, not that the work was done.** Judge a run by what it produced: open the run, count what it read and wrote, and check the record in the target system.
2. **Failure comes first in the message.** Write into the prompt: if nothing could be read, the target system could not be reached or the run stopped early, the alert and the last message start with "did not work" and the reason. If only some sources failed, they start with the names of those sources. A result of 0 and a broken run must not look the same. No links and no text copied from a page in an alert.
3. **Something outside the task notices a run that never came**, because a run that does not start sends no alert. The simplest check is a repeating reminder on Boris's phone just after the run is due.
4. **Check the network before the first run.** The default cloud environment reaches only a list of allowed sites. A task that reads other sites needs an environment used by that task alone, which Boris sets.
5. **Give it only the connectors it needs.** A new cloud task includes every connected one by default, so take the others off this task, never off the account. In the task above the lists of permitted tools did not stop other tools from running, so write the limits into the prompt too and check in a run's log what was used.
6. **The task keeps its own copy of the prompt.** A change in the repository does nothing until the copy is updated. Compare the two after every change, for example by hash.
7. **Look back more than twice the longest gap between two runs** and skip whatever the system of record already holds. Then one missed run loses nothing and no bookmark has to be stored.
8. **A green local test says nothing about the scheduled run.** Read the first real run in full. A task that writes into a system of record also needs limits in its prompt, hard cases in its test and a read-back of what it wrote.
9. **No production job on a timer inside a session.** It fires only while that session is open and expires after 30 days.
