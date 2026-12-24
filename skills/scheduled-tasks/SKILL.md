---
name: scheduled-tasks
description: "Lessons for tasks that run on a schedule without anyone watching. Load before you create, change or judge a cloud scheduled task (routine), a scheduled CI job or a timer in a session, and before you say that one works."
---

# Scheduled tasks

Learned from a cloud task that showed three runs as succeeded while none of them opened a single web page (2026-12-24).

1. **Succeeded means the session ended, not that the work was done.** Judge a run by what it produced: open the run, count what it read and wrote, and check the record in the target system.
2. **Failure comes first in the message.** The prompt says: if a source could not be reached or the run stopped early, start the alert and the last message with "did not work", name the source that failed and give the reason. A result of 0 and a broken run must not look the same.
3. **Something outside the task notices a run that never came.** A run that does not start sends no alert. Ask Boris before you create a second scheduled task for this.
4. **Check the network before the first run.** The default cloud environment reaches only a list of allowed sites. A task that reads other sites needs its own environment with wider access, which Boris sets.
5. **Give it only the connectors it needs.** A new cloud task gets every connected one by default, so remove the rest. Lists of permitted tools did not stop other tools from running, so write the limits into the prompt too and check a run's log for what was used.
6. **The task keeps its own copy of the prompt.** A change in the repository does nothing until the copy is updated. Compare the two after every change, for example by hash.
7. **Look back further than the gap between two runs** and remove repeats against the system of record. Then one missed run loses nothing and no bookmark has to be stored.
8. **A green local test says nothing about the scheduled run.** Read the first real run in full. A task that writes into a system of record also needs hard cases in its prompt and a read-back of what it wrote.
9. **No production job on a timer inside a session.** It fires only while that session is open and expires after 30 days.
