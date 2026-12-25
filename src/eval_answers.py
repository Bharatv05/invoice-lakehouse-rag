import os
import re
import time

import pandas as pd

from src.answer import ask

RESULTS = "eval/results.csv"


def is_correct(row, answer):
    """Compare one answer with the known right answer."""
    answer = answer.replace("\u2019", "'")
    if row["kind"] == "no_vendor":
        return "name one vendor" in answer
    if row["kind"] == "not_found":
        return "couldn't find that in the contracts" in answer

    text = re.sub(r"V\d{3}", "", answer)
    numbers = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)}
    return numbers == {float(row["expected"])} and row["source"] in answer


def ask_with_retry(question, assistant, tries=4):
    for attempt in range(tries):
        try:
            return ask(*assistant, question)
        except Exception as e:
            busy = getattr(e, "code", None) in (429, 500, 503)
            if not busy or attempt == tries - 1:
                raise
            print("Busy, waiting a minute...")
            time.sleep(60)


def run(questions, assistant, pause=13):
    """Ask every question, saving each answer so a stopped run can continue."""
    done = pd.read_csv(RESULTS).to_dict("records") if os.path.exists(RESULTS) else []
    asked = {r["question"] for r in done}

    for row in questions.to_dict("records"):
        if row["question"] in asked:
            continue
        answer = ask_with_retry(row["question"], assistant)
        done.append({**row, "answer": answer, "correct": is_correct(row, answer)})
        pd.DataFrame(done).to_csv(RESULTS, index=False)
        print(len(done), done[-1]["correct"], row["question"])
        if row["kind"] != "no_vendor":
            time.sleep(pause)
    return pd.DataFrame(done)
