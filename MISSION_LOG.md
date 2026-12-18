# Mission Log

## Mission 01: Find the Signal

### Checkpoint evidence

Mission 1 passed. Characters: 1,115,394. Training characters: 1,003,854. Validation characters: 111,540.

![Mission 1 checkpoint and experiment output](mission_evidence/mission01_checkpoint_and_experiment.png)

### Experiment

I printed three 120-character samples from the dataset, starting at 0.0, 0.5, and 0.9 of the way through the text.

After performing the experiment I noticed that a model trained on this text would have to learn spelling, speaker-label formatting, line breaks, and style. First, in sample one the speaker label is "First Citizen:" in normal capitalization. However, in sample 3, the labels "GREMIO:" and "BAPTISTA:" are in all caps. I also noticed that a blank line separates one speaker's turn from the next, as well as repeated names and phrasing such as "Good morrow, neighbour...". Lastly, I noticed in sample 3 it starts mid sentence at "?'" and sample 2 ended on "And" mid thought.

### Questions

1. **What is the model's training objective?**
   The model's training objective is to read a sequence of characters and predict the next character. For example, given "First Citize", it should predict "n" as the next character. Training adjusts the model to make that guess more likely to be correct. Because the target is just the next character in the text, no one has to label the data.

2. **Which split changes the weights?**
   The training split is the one that changes the model's weights. In this experiment I had about 1,003,854 training characters and 111,540 validation characters. During training, the model predicts on the training text and computes the loss (how wrong its predictions are). The weights are then updated to reduce that loss. The validation split is only used to measure performance; it never updates the weights.

3. **Why keep validation separate?**
   Validation is kept separate because it is text the model has never been trained on. If you test on text it has already seen, a model that memorized it could still score very well. A validation score shows whether the model generalizes to new text.

## Mission 02: Invent an Alphabet

### Checkpoint evidence

Mission 2 passed. Vocabulary size: 65. The encode/decode round trip for "hello" gave `[46, 43, 50, 50, 53]` and decoded back to "hello". The checkpoint batch showed the target string is the input string shifted one character.

![Mission 2 checkpoint and experiment output](mission_evidence/mission02_checkpoint_and_experiment.png)

### Experiment

I changed BLOCK_SIZE to 8, ran one batch, and decoded a row, then did the same with 64.

With BLOCK_SIZE 8 the batch shape was (64, 8) and the row was `'\nSOMERSE'`. At 8 characters, the model could only see a fragment of a name. At 64, the batch shape was (64, 64) and the model could see a full line of dialogue (`' dearest Perdita,\nWith these forced thoughts...'`). What didn't change was the vocabulary, which stayed at 65 characters. The target was still the input shifted one character.

### Questions

1. **Why do we use character tokens instead of words or subwords in this project?**
   We use character tokens instead of words or subwords because the vocabulary is tiny, 65 characters versus tens of thousands of words. This keeps the model small and simple. Also, no word is "unknown" because anything can be spelled out. The trade-off is that sequences get longer and the model has to learn spelling.

2. **What does it mean if encode → decode changes the phrase?**
   It would mean the tokenizer is losing or mixing up information, so the `stoi` and `itos` tables don't match. This is why my Cell 1 check, `assert decode(token_ids) == phrase`, is useful.

3. **What does BLOCK_SIZE control, and what does BATCH_SIZE control?**
   BLOCK_SIZE controls how many characters long each example is, which is the context length. BATCH_SIZE is how many examples are processed at once, seen in the shapes (64, 8) and (64, 64).
