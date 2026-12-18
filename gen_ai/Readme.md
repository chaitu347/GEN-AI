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


## Day 4: Comparing Prompt Versions with a Test Set

**Goal:** stop changing prompts by feel. Build a test set, run two prompt versions on it, and compare scores.

### What I built
`day4/day4_compare.py` runs the same 24 test messages through two prompt versions and prints a score for each.

- **Version A:** a basic prompt with the field rules.
- **Version B:** a system instruction (role and number rules such as 1 lakh = 100,000 and a dozen = 12) plus three few-shot examples.

Each test keeps the message and its correct answer together as one tuple: `(message, quantity, price_each)`. That way a question can't shift away from its answer.

### Results
| Version | Answered correctly | Errors |
|---|---|---|
| A (basic prompt) | 23/23 | 1 (503 server busy) |
| B (system instruction + examples) | 23/23 | 1 (503 server busy) |

**Conclusion:** both versions got everything they answered right, so this test can't separate them. For simple extraction, the basic prompt was already enough. System instructions and examples should matter more on harder tasks, and a prompt should be only as complicated as the task needs.

### What I learned
- An error is not a wrong answer. My first run counted `429 RESOURCE_EXHAUSTED` as mistakes, so Version B scored 6/12 and looked bad when the model had never answered those messages. Errors are now counted separately and kept out of the score.
- Error codes: 4xx means my request is wrong (404 wrong model name), 429 means too many requests, and 5xx means a server problem (503 busy). I retry 429, 503 and empty replies, and I stop immediately on other errors because those are my own bugs.
- Data leakage: few-shot examples must be different from the test messages. Otherwise the model can copy the answer and the score measures memory, not skill.
- Change one thing at a time. Version B changes two things at once, so it can't show which one helped.
- A test that every version passes can't tell me which prompt is better. A useful test includes cases where the basic version fails.
- Every new terminal needs the virtual environment activated again. `No module named 'dotenv'` meant I was missing `(venv)`.

### Files
| File | Purpose |
|---|---|
| `day4_compare.py` | Runs the test set through Version A and Version B and prints scores |

### How to run
1. Activate the virtual environment, then `python -m pip install -r requirements.txt`
2. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
3. From inside the `day4` folder: `python day4_compare.py`

Free-tier limits apply. The script waits between requests and retries on 429 and 503. If you still hit limits, wait a few minutes or switch the `MODEL` name at the top of the file.

### Next
Day 5: embeddings and semantic search, the retrieval half of RAG.

## Day 5: Embeddings and Similarity

**Goal:** make a program tell which sentences mean the same thing, even when they share no words. This is the retrieval half of RAG.

### What I built
Four small scripts in the `day5` folder, each adding one idea:

| File | What it does |
|---|---|
| `part1_closeness.py` | Describes things with two numbers (animal-like, vehicle-like) and measures the gap between them |
| `part2_embed.py` | Asks Gemini's embedding model to turn one sentence into numbers |
| `part3_similarity.py` | A similarity score where a higher number means closer meaning, tried on tiny lists |
| `part4_compare.py` | Embeds real sentences and compares them with the similarity score |

### Results
One sentence became **3072 numbers**, and every sentence gets the same count.

Similarity scores against the refund sentence ("Refunds are credited to your original payment method within 5 business days."):

| Compared sentence | Score |
|---|---|
| Same meaning, different words ("Your money will be returned to the card you paid with in about a week.") | 0.757 |
| Same meaning, as a question ("how do I get my money back?") | 0.627 |
| Same shop, different topic (gift wrapping) | 0.559 |
| Nothing to do with the shop (weather in Hyderabad) | 0.500 |

### What I learned
- An embedding is a list of numbers that represents the meaning of a text. Texts with similar meaning get similar numbers.
- Sentences with the same meaning scored highest even though they share almost no words, which is search by meaning.
- **The ranking is reliable, but the exact score is not.** An unrelated sentence still scored 0.5, not 0, so a score is not a percentage of "how related".
- The gaps can be small (0.500 vs 0.559), so a cutoff for "I don't know" has to be chosen by testing real questions, not guessed.
- Several texts can be embedded in one call, which saves time and free-tier quota.
- Python lists start counting at 0, so the first sentence's numbers are `vectors[0]`.

### How to run
1. Activate the virtual environment, then `python -m pip install -r requirements.txt`
2. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
3. From inside the `day5` folder: `python part4_compare.py`

If the embedding model name errors, change `gemini-embedding-001` to `gemini-embedding-2`.

### Next
Day 6: search a list of FAQ lines by meaning, and return "I don't know" when nothing fits.

## Day 6: Semantic Search with an "I Don't Know" Cutoff

**Goal:** search a shop FAQ by meaning, and refuse to answer when nothing fits.

### What I built
Four scripts in the `day6` folder, each adding one idea:

| File | What it does |
|---|---|
| `part1_prepare.py` | Turns 10 FAQ lines into embeddings in one request |
| `part2_search.py` | Embeds a question and ranks the FAQ lines by similarity |
| `part3_cutoff.py` | Tests questions with and without answers in the FAQ, to study the cutoff |
| `part4_idk.py` | Interactive search that answers, or says "I don't know" below the cutoff |

### Results

**First test: 12 questions (7 answerable, 5 not)**
- All 7 answerable questions matched the correct FAQ line. The lowest best-score was **0.627**.
- All 5 unanswerable questions matched wrong lines. The highest best-score was **0.573**.
- The two groups were separate, so I set the cutoff at **0.60**, halfway between them.

**Interactive search**
| Question | Result | Score |
|---|---|---|
| how do I get my money back? | Refund line | 0.627 |
| can I pay with UPI? | Payment line | 0.785 |
| how do I cook biryani? | I don't know | 0.515 |
| what is the capital of France? | I don't know | 0.521 |
| do you sell phones? | I don't know | 0.593 (only 0.007 below the cutoff) |

**Failure hunt: same-topic questions the FAQ cannot answer**
| Question | What it returned | Score |
|---|---|---|
| how much does a laptop cost? | Laptop warranty line | 0.694 |
| can I change my delivery address? | 7-day return line | 0.626 |

Both should have said "I don't know". After adding them to the test, the groups overlapped: the lowest answerable score (**0.627**) was lower than the highest unanswerable score (**0.694**). No single cutoff can separate them.

### What I learned
- Embed the documents once, and embed only the question each time.
- Search always returns something, even for "what is the capital of France?", so a cutoff is needed.
- A similarity score shows how close the topic is, not whether the text is true or actually answers the question.
- Cutoff too low: wrong answers get shown. Cutoff too high: answerable questions get refused.
- Same-topic traps score as high as correct matches. "how much does a laptop cost?" scored 0.694, higher than four of my correct answers.
- A cutoff works as a first filter for clearly off-topic questions, but it can't catch on-topic questions that the text doesn't answer. A second check is needed.
- My test set is small (14 questions), so the cutoff is a setting to keep checking, not a fixed number.

### How to run
1. Activate the virtual environment, then `python -m pip install -r requirements.txt`
2. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
3. From inside the `day6` folder: `python part4_idk.py`

If the embedding model name errors, change `gemini-embedding-001` to `gemini-embedding-2`.

### Next
Day 7: chunking longer text and saving embeddings in a vector database (Chroma). Then RAG, where the chat model reads the retrieved text and says "I don't know" when it doesn't contain the answer.


## Day 7: Chunking and Caching Embeddings

**Goal:** split long text into searchable pieces, search them by meaning, and save the embeddings so they aren't recomputed on every run.

### What I built
| File | What it does |
|---|---|
| `part1_chunk.py` | Splits a 92-word store policy into fixed-size chunks with plain Python |
| `part2_overlap.py` | Adds overlap so neighbouring chunks share words |
| `part3_search_chunks.py` | Embeds the chunks and searches them with a question |
| `part4_cache.py` | Saves chunks and embeddings to a JSON file and loads them on later runs |
| `part5_chroma.py` | Same idea with Chroma. **Written but not run**, see below |

### Results

**Chunk counts for the same 92 words (chunk size 20)**
| Overlap | Chunks |
|---|---|
| 0 | 5 |
| 5 | 6 |
| 10 | 9 |

**Search over 9 chunks (size 20, overlap 10)**
| Question | Winning chunk | Score | Holds the answer? |
|---|---|---|---|
| what does the warranty cover? | chunk 7 | 0.713 | Yes (the start of the sentence is in chunk 6) |
| when is support open? | chunk 8 | 0.707 | Yes (chunk 9 tied at 0.707) |
| how long do refunds take? | chunk 5 | 0.664 | Has the time, but not the word "Refunds" (chunk 4 was 0.001 behind) |

**Stale cache test**
| Run | Question | Best match | Score |
|---|---|---|---|
| Cache built before I added a sentence about festival days | what is offered on festival days? | chunk 9, unrelated ("to six in the evening...") | 0.571 |
| After deleting the cache and rebuilding | what is offered on festival days? | chunk 9, with the new sentence | 0.713 |

### What I learned
- **Chunking:** one vector for a long document blurs several topics together, so I embed small pieces instead.
- **Fixed-size cuts land mid-sentence.** Overlap recovers some of them, but a sentence of 17 to 19 words only survives if a chunk starts near it.
- **Overlap has a cost:** more chunks, and neighbours score almost the same, so a lead of 0.001 means nothing.
- The answer can be spread across neighbouring chunks, so a RAG system should send the top few chunks to the model, not just the winner.
- **A cache can go stale without any error.** The program loaded the old saved chunks and returned an unrelated chunk. Changing `chunk_size` has the same effect, because the saved file keeps the settings it was built with. The cache must be deleted for new text or new settings to apply.
- Two joined words (`email.We`) showed that a sentence needs a space before it, because the text is split into words at spaces.
- Chroma returns a list of lists, with one inner list per question, so I use `[0]` to pick the results for my one question.

### Not completed: Chroma
`part5_chroma.py` stores the chunks in a Chroma vector database. On my laptop `import chromadb` fails with:

```
ImportError: DLL load failed while importing cygrpc: An Application Control policy has blocked this file.
```

Windows Smart App Control is On and blocks `cygrpc`, a file that `grpcio` (which Chroma needs) uses. A forced reinstall of `grpcio` did not change it. I left the security setting as it is. The code is untested. I plan to try it in Google Colab.

### How to run
1. Activate the virtual environment, then `python -m pip install -r requirements.txt`
2. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
3. From inside the `day7` folder: `python part4_cache.py`

Delete `chunks_cache.json` whenever you change the text or the chunk settings.

### Next
Day 8: a first RAG. Retrieve the top chunks, then let the chat model answer only from them, and say "I don't know" when they don't contain the answer.


## Day 8: First RAG (Retrieve, then Generate)

**Goal:** let the chat model answer a question using only the chunks my search found, and say "I don't know" when they don't contain the answer.

### What I built
| File | What it does |
|---|---|
| `part1_prompt.py` | Builds the prompt by hand from a question and chunks, with no AI call |
| `part2_answer.py` | Sends that prompt to the chat model and prints the answer |
| `part3_rag.py` | Full loop: search my Day 7 chunks, send the top 3 to the model, print the answer |
| `rag_core.py` | The same pipeline as reusable functions (`retrieve`, `build_prompt`, `answer_question`) |
| `part4_eval.py` | Runs a test list through the system and prints a score |

How it works:
```
question -> embed -> top 3 chunks (retrieve) -> prompt with the chunks -> chat model (generate) -> answer or "I don't know"
```

### Results

**Run of `part3_rag.py` on 7 questions (read by eye)**
| Question | Top chunk (score) | Answer |
|---|---|---|
| what does the warranty cover? | chunk 7 (0.713) | factory defects but not accidental damage |
| when is support open? | chunk 8 (0.707) | nine in the morning to six in the evening, Monday to Saturday |
| how long do refunds take? | chunk 5 (0.664) | within five business days |
| what is offered on festival days? | chunk 9 (0.716) | free gift wrapping |
| how much does a laptop cost? | chunk 6 (0.619) | I don't know. |
| can I change my delivery address? | chunk 3 (0.577) | I don't know. |
| who is your CEO? | chunk 9 (0.548) | I don't know. |

**Evaluation with `part4_eval.py`** (fill in from your own output)
| Measure | Result |
|---|---|
| Answerable questions answered correctly | FILL_IN / FILL_IN |
| Unanswerable questions refused correctly | FILL_IN / FILL_IN |
| Errors (not counted) | FILL_IN |
| Effect of `K = 1` instead of `K = 3` | FILL_IN |

### What I learned
- **Retrieve** finds the most relevant text with embeddings. **Generate** is the chat model writing an answer from that text, not from its own memory.
- The rule "answer using ONLY the text, otherwise reply exactly: I don't know." makes refusals a fixed phrase my code can detect.
- Same-topic questions that the text cannot answer ("how much does a laptop cost?") were refused by the model. On Day 6, a similarity score alone could not catch this kind of question. The two days used different texts (a 10-line FAQ versus a 92-word policy), so this is a sign, not a controlled comparison. With my Day 6 cutoff of 0.60, the laptop question (0.619) would have passed the filter.
- I send the top 3 chunks, not only the best one, because an answer can be split across neighbouring chunks (the warranty sentence sat in chunks 6 and 7).
- A test that errors is not a wrong answer. My first evaluation showed `0 / 0` and 10 errors, because I unpacked two values from a function that returned a list of three, and because importing a file runs all its code. Errors are counted separately and kept out of the score, and a `0 / 0` result means to read the errors first.
- A keyword check is rough: it can fail a correct answer in different words and pass a wrong one that contains the word. The test set is small, so a good score only means these questions passed.

### How to run
1. Run `part4_cache.py` once in the `day7` folder, so `chunks_cache.json` exists.
2. Activate the virtual environment, then `python -m pip install -r requirements.txt`
3. Create a `.env` file with your own key: `GEMINI_API_KEY=your_key_here`
4. From inside the `day8` folder: `python part4_eval.py`

Each test makes 2 requests. If you see 503 or 429 errors, wait a minute and run again, or change the model name in `rag_core.py`.

### Next
Day 9: answers that show their sources, and RAG over a real document (my first mini project).

## Day 9: Answers with Sources

**Goal:** make the model say which retrieved chunks it used, translate those labels back into real chunks, and measure whether the citations support the answers.

### What I built
| File | What it does |
|---|---|
| `part1_cite.py` | Asks the model to end its answer with a `Sources:` line |
| `part2_sources.py` | Reads that line in code and prints the real source chunks |
| `cite_core.py` | Reusable functions: build the prompt, split the reply, translate labels into chunks |
| `part3_eval_cite.py` | Runs a test list and measures answers, citations and refusals |

### How it works
The prompt labels each chunk `[1]`, `[2]`, `[3]` (positions in the prompt, not cache chunk numbers). The model writes `Sources: [2]`. My code reads those digits and uses `found[label - 1]` to get the real chunk (`-1` because list positions start at 0 but labels start at 1). Labels outside the range are counted as invalid.

### Results (11 questions, top 3 chunks)
| Measure | Normal order | Reversed order |
|---|---|---|
| Answerable, answer correct | 7 / 7 | FILL_IN |
| Answerable, a cited chunk contains the answer | 7 / 7 | FILL_IN |
| Unanswerable, refused with no sources | 4 / 4 | FILL_IN |
| Invalid source labels | 0 | FILL_IN |
| Errors (not counted) | 0 | FILL_IN |

### What I learned
- The `Sources:` line is text the model writes, not something my code computes. It only appears because the prompt asks for that format, with an example.
- With a loose instruction ("the pieces you used") the model cited all three chunks for every question, even for "I don't know". After I changed it to "ONLY the pieces that contain the information" and "no Sources line for I don't know", most answers cited one or two chunks and refusals cited none.
- `k` controls how many chunks are sent. The model decides how many to cite, and prompt wording changes that.
- A citation is a claim by the model, not proof. I check it by testing whether the cited chunk's own text contains the expected answer.
- Limits of my test: it is small, I tuned the prompt on some of these questions, the keyword check accepts a citation if any cited chunk contains any expected word, and it can't judge wording (one correct-by-keyword answer was awkwardly phrased).

### How to run
1. Make sure `day7/chunks_cache.json` exists (run `part4_cache.py` in `day7`), and copy `rag_core.py` from `day8` into `day9`.
2. Activate the virtual environment and create a `.env` file with your key.
3. From the `day9` folder: `python part3_eval_cite.py`. Set `REVERSE = True` at the top to test reversed chunk order.

### Next
Day 10: RAG over a real PDF, with page citations.

### Results (17 tests, top 3 chunks)
| Measure | Normal order | Reversed order |
|---|---|---|
| Answerable, answer correct | 10 / 10 | FILL_IN |
| Answerable, a cited chunk contains the answer | 10 / 10 | FILL_IN |
| Unanswerable, refused with no sources | 6 / 6 | FILL_IN |
| Invalid source labels | 0 | FILL_IN |
| Errors (not counted) | 1 (429 quota) | FILL_IN |

Three of the answerable tests and three of the traps were written after I had tuned the prompt. The reversed column uses only the first 11 tests, to save quota.

### More things I learned
- 3 of the cited chunks contained none of the expected words. All three were neighbours holding part of the same sentence (for example the start of the warranty sentence, with "year" in the next chunk). Fixed-size chunking spreads one answer across chunks, and the keyword check cannot tell a half-answer from an irrelevant citation.
- A counter printed inside a loop shows a running total. I read it as a per-question number at first.
- One test was lost to a 429 quota error, and it is left out of the score.

Day 10
