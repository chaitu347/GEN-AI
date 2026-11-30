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

DAY 3
