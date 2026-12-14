# Live demo guide

About 5 minutes. The demo works offline and does not change any project file.

## Before presenting

- Start the demo early. It takes about 30 seconds to train the models.
- Make the terminal full screen and the text large (`Ctrl` + `+`).
- Take screenshots of examples 1, 4 and 5 as a backup.

```powershell
.\.venv\Scripts\python.exe scripts\demo.py
```

Type an example number, or type any comment. Type `q` to quit.

## What to show and say

**Start screen.** "The models are trained on 1,129 comments. Their accuracy is the same as in our report,
0.618 and 0.597, and all 283 test predictions match our saved results."

| Type | What happens | What to say |
|---|---|---|
| `1` | Every method says positive | "First the comment is cleaned. Words like *this* and *is* are removed. Then the lexicons score it, and TF-IDF turns the words into numbers for the models." |
| `2` | TextBlob says neutral, the rest say negative | "TextBlob gives this a total of zero. Our models learned from our comments that *scary* and *lose* are negative." |
| `3` | Every method says neutral | "This is only a question, with no clear feeling." |
| `4` | Lexicons say negative, **both models say positive** | "The lexicons handle *not good*. Our models read *not* and *good* separately, and *good* has the stronger effect. This is a limit of using single words." |
| `5` | Every method says positive, but our label is negative | "This is a real test comment. It is sarcastic. Every method is misled by *great*." |

Example 6 (`I love this ❤`) shows that emoji are kept as words.

**Optional: capitals and punctuation.** Type `this is great`, then `This is GREAT!!!`. VADER goes from 0.625 to 0.772.
The two models do not change, because their text is in lowercase with no punctuation.

**Let the audience try.** Ask someone for a comment in English. A wrong answer is fine: the best model is right on about
6 out of 10 comments. Look at the TF-IDF line to explain it.

## If something unexpected happens

- **"Never seen in training, so ignored":** the word was not in the training comments, so the models cannot use it.
- **"(no known words)":** the models have nothing to read and fall back on what they learned about the labels in general.
- **Filipino comment:** the lexicons usually give zero because they are made for English. We translated our comments for this reason.
- **The percentages** are how sure the model is, not its accuracy.

## If asked to show the code

| Step | File |
|---|---|
| Cleaning, tokens, stopwords, lemmas | `src/text.py` |
| VADER, TextBlob, AFINN | `src/lexicons.py` |
| TF-IDF and the two models | `scripts/06_ml.py` |
| This demo | `scripts/demo.py` |
