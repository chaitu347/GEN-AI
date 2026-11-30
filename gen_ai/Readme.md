# Gen AI Learning

My journey to become a gen AI developer, learning by building.

## Day 1
- Set up Python virtual environment
- Called the Gemini API for the first time
- Learned: prompt, API key, tokens, temperature, hallucination
- Experiment: compared temperature 0 and 1.5 over several runs
- Handled API errors (404 model not found, 503 server busy)

## How to run
1. Create a venv and run `python -m pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your own API key
3. Run `python first_call.py`


## Day 2: Structured Data Extraction with Gemini

**Goal:** turn messy customer messages into clean JSON that Python can use.

### What I built
`day2_extract.py` sends each customer message to the Gemini API and gets back structured JSON with these fields: `name`, `item`, `quantity`, `price_each`, `date`, `email`. It then calculates the total bill for each item.

Example input:
> "yo this is Priya, got 3 phones last friday at 20k each"

Output:
```json
{"name": "Priya", "item": "phone", "quantity": 3, "price_each": 20000, "date": "last friday", "email": null}
```

### What I learned
- How to ask the model for JSON (`response_mime_type="application/json"`) and convert it with `json.loads`
- Why exact types matter: `"45000 rupees"` is text, so Python repeated it instead of doing maths
- A prompt is a request, not a guarantee, so I also validate the output in code
- The model can return a list instead of a single dictionary when a message has several items, so my loop handles both
- Missing information should be `null`, not `0`, because `0` looks like real data
- Every prompt change can break something else, so I rerun all test messages and read the whole output

### Bugs I found and fixed
| Problem | Cause | Fix |
|---|---|---|
| Total printed as `45000 rupees45000 rupees` | Price came back as text | Specified number types in the prompt and checked them in code |
| `TypeError: list indices must be integers` | Two items in one message returned a list | Wrapped single results in a list and used a nested loop |
| Customer name filled with the item or the message text | New prompt rule confused the `name` field | Defined `name` strictly as a person's name, or `null` |
| Refund message gave a total of 0 | Model used `0` for missing numbers | Added "or null" rules and a `not` check in code |

### Known limitation
Ambiguous messages are guesses. For "five cars worth forty five crore" the model assumed the total, not the price per car, and nothing in the output

## Day 3: Batch Extraction Pipeline (File → Gemini → CSV)

**Goal:** stop typing messages into the code. Read many customer messages from a file, extract the details with Gemini, save the results to a CSV, and measure how accurate they are.

### What I built
`day3/day3_batch.py` does five things:
1. Reads customer messages from `messages.txt`, one per line
2. Sends each message to the Gemini API and gets structured JSON back
3. Calculates `total = quantity × price_each` for every item
4. Saves everything to `results.csv`, which opens in Excel
5. Compares the model's answers with an answer key I wrote myself and prints the accuracy

### Results
- Test set: **YOUR_NUMBER messages** (replace with how many you tested)
- Accuracy on quantity and price: **YOUR_SCORE** (for example 10/10, replace with your real result)

### What I learned
- Reading files with `open()` and `with`, and writing CSV files with `csv.DictWriter`
- `try / except` so one failed request doesn't stop the whole batch
- A progress counter (`enumerate`) and a pause between requests (`time.sleep`) for free-tier limits
- Building a small evaluation: write the correct answers first, then let code mark the model
- A checker can be wrong too, so I tested mine by breaking the answer key on purpose. The row-count guard refuses to give a score when the lists don't line up
- Limits of my check: it only compares quantity and price, it assumes one item per message, and the answer key is only as good as my own reading of the messages

### Files
| File | Purpose |
|---|---|
| `day3_batch.py` | The full pipeline |
| `messages.txt` | Input messages |
| `results.csv` | Output table |
| `practice_files.py`, `practice_csv.py` | Small practice scripts for reading and writing files |

### How to run
1. Install packages: `python -m pip install -r requirements.txt`
2. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
3. From inside the `day3` folder: `python day3_batch.py`

Free-tier models can return 503 (busy). If that happens, wait a minute or change the `MODEL` name at the top of the file.

### Next
Day 4: improving prompts with system instructions and few-shot examples, and measuring each change with the accuracy check.
