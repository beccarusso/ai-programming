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

## Mission 03: Make It Speak Badly

### Checkpoint evidence

The loss fell during training (step 0: 4.72, step 100: 3.52, step 200: 2.93, step 300: 2.67, step 400: 2.55). Generation ran without shape errors. Before training the output was random symbols; after training it had spaces, line breaks, and punctuation.

![Mission 3 before and after training](mission_evidence/mission03_checkpoint_before_after_training.png)

### Experiment

![Mission 3 experiment: 20 vs 500 steps](mission_evidence/mission03_experiment_20_vs_500_steps.png)

I trained two bigram models with the same seed (1337), one for 20 steps and one for 500. I generated 300 characters from the same "ROMEO:" prompt with the same sampling seed (42). After 20 steps, the final loss was 4.442 and the output was still essentially random. It had capitals, lowercase, and symbols ($, ;, !) mixed together, and there were no recognizable words. After 500 steps, the final loss was 2.529 and the output looked more like text. Spaces and line breaks appeared, so there were separate lines, which often started with a capital and ended with a period or a "!". Short word-like chunks showed up ("tis", "te", "mod", "thand"), and common letter pairs became more plausible. What's still wrong is that words are mostly garbled and stray symbols (&, $) remain. Dialogue structure like "NAME:" only appears by accident. This is because a bigram sees only the one previous character, so it learns which characters tend to follow which, but not whole words or sentences.

### Questions

1. **Why build a bigram model first when we know it will be bad?**
   We build a bigram model first because it's the simplest language model, which predicts the next character only from the current one. It gives us a working pipeline (data, loss, training loop, generation) before we add complexity. This is great to be used as a baseline, as later models can be compared against it to show what attention and Transformers add. Additionally, if something breaks, a simple model is easier to debug. For example, my loss fell from 4.72 to about 2.5, but the text was still garbled.

2. **What are logits?**
   Logits are the model's raw guesses for the next character, one per vocabulary entry (65 of them in this experiment), before they're turned into probabilities. Softmax converts them into probabilities. Training compares them with the true next character through the loss. At generation time, the model samples from the probabilities.

3. **What are the five important actions in the training loop?**
   The five key actions are: (1) get a batch of inputs and targets (`get_batch`); (2) forward pass: compute the logits and the loss; (3) clear old gradients (`zero_grad`); (4) backpropagate (`loss.backward()`); (5) update the weights (`optimizer.step()`).

## Mission 04: Give It a Memory

### Checkpoint evidence

The shapes matched the expected structure: token IDs (64, 128) = (batch, time); token vectors (64, 128, 64) = (batch, time, embedding); context vectors (64, 128, 64); logits (64, 128, 65) = (batch, time, vocabulary).

![Mission 4 checkpoint shapes](mission_evidence/mission04_checkpoint_shapes.png)

### Experiment

![Mission 4 experiment: identity vs causal](mission_evidence/mission04_experiment_identity_vs_causal.png)

I trained two models with the same seed and steps, one using causal averaging and one using an identity matrix, and generated 300 characters from the same "ROMEO:" prompt. Causal averaging ended with a train loss of 3.122 and a validation loss of 3.168, while identity ended with 2.464 and 2.495, so identity was better on both. Its text also had more line breaks and word-like chunks, while the causal output was mostly scrambled. I was surprised by this, because I expected more context to help. Causal averaging gives every earlier character equal weight, which also dilutes the current character's signal. The identity matrix keeps only the current character, which is what next-character prediction mostly depends on here. Context only helps if the model can choose which positions matter, which is what attention should add.

### Questions

1. **Why is a token ID not enough? Why do we need embeddings?**
   A token ID isn't enough because an ID is an arbitrary number with no meaning. Additionally, an embedding is a learned vector, so similar characters can end up with similar vectors. Consequently, a single number can't carry any information about how a character is used, but a 64-number vector can be changed during training to capture that.

2. **Why is position information necessary?**
   Position information is necessary because without position, the model can't tell the order. For example, "dog bites man" and "man bites dog" use the same tokens in a different order.

3. **What does the lower-triangular matrix enforce?**
   The lower-triangular matrix enforces that each position can only use itself and earlier positions. This stops the model from peeking at future characters, which would be cheating.

## Mission 05: Teach It What Matters

### Checkpoint evidence

The attention map from one untrained causal head is lower triangular: everything above the diagonal has zero weight, and each row spreads its weight over itself and earlier positions.

![Mission 5 attention map](mission_evidence/mission05_checkpoint_attention_map.png)

### Experiment

![Mission 5 attention map with no causal mask](mission_evidence/mission05_experiment_no_mask_map.png)

![Mission 5 loss with and without the mask](mission_evidence/mission05_experiment_loss_with_without_mask.png)

For experiment 5, I removed the causal mask from the attention head, plotted the attention map, and then trained two small attention models, one with the mask and one without, using the same seed. With the mask, the map was lower triangular, with zero weight above the diagonal. Without it, the map was a full square, so positions could attend to later ones. With the mask, the train and validation losses were about 2.499 and 2.518. Without it, both dropped to 0.024. This is because without the mask, each position can see the next character, which is the answer it's trying to predict, so the model copies it instead of learning. A suspiciously low loss should make me check for leakage before I trust the model.

### Questions

1. **What are query, key, and value in one sentence each?**
   The query is what the current position is looking for, the key is what each position offers to be matched against, and the value is the information that gets passed along when a position is attended to. The query–key match decides how much weight each position gets. Then, the values are what get mixed together.

2. **Why do we scale the dot products by `head_size ** -0.5`?**
   We scale the dot products by `head_size ** -0.5` because dot products get larger as the head size grows. Large scores make softmax saturate, therefore almost all the weight goes to one position and the gradients become tiny. Scaling keeps the scores in a moderate range so the attention stays spread out and stays trainable.

3. **Why must the mask be applied before softmax?**
   The mask must be applied before softmax because softmax turns `-inf` into exactly zero weight. It then renormalizes the remaining positions so each row still sums to 1. If the mask were applied after softmax, the future positions would already have taken some of the probability, and zeroing them afterward would leave rows that don't sum to 1. Masking first means the future gets no weight at all.

## Mission 06: Assemble the Transformer

### Checkpoint evidence

The model (n_embd=128, 4 heads, 4 layers, dropout 0.15) produced logits of shape (64, 128, 65) = (batch, time, vocabulary). The initial loss was 4.183, which is finite and close to ln(65) for an untrained model. The model has 824,897 parameters.

![Mission 6 checkpoint](mission_evidence/mission06_checkpoint_gpt_forward.png)

### Experiment

![Mission 6 parameter counts for 1, 2, and 4 layers](mission_evidence/mission06_experiment_parameter_counts.png)

For experiment 6, I created the Transformer with 1, 2, and 4 layers (all with n_embd=128 and 4 heads) and printed the parameter counts without training. The numbers were 231,233 for 1 layer, 429,121 for 2 layers, and 824,897 for 4 layers. What did grow: the parameters inside the blocks grow by 197,888 for every layer added (attention, feed-forward, and layer norms). What didn't grow: the 33,345 parameters outside the blocks stayed the same (embeddings, final layer norm, and output head). I predict the 4-layer model will train the slowest because every step passes the data through each block in sequence, so there is about 4× the block computation compared with the 1-layer model, as well as more parameters to update and more GPU memory used. Depth adds parameters and compute linearly, so more layers means a bigger, slower model per step.

### Questions

1. **Why does one attention head need multiple heads (multi-head attention)?**
   We use multiple heads because one head produces a single attention pattern per position, so it has to decide what to focus on all at once. Conversely, several heads run in parallel, and each can learn a different pattern, such as the previous character, the speaker name, or the start of a line. The outputs are concatenated and mixed by a projection layer, so the model combines several views. My model had 128 dimensions split into 4 heads of 32 each.

2. **What is the role of the feed-forward layer compared to attention?**
   The feed-forward layer works on each position's vector separately and expands to 4× the width (128 to 512) and back, which gives the model extra capacity to compute. It's where the model processes and transforms what attention gathered, while attention moves information between positions. It decides which earlier characters matter for the current one.

3. **What is the purpose of residual connections?**
   Residual connections add the block's input back to its output (`x = x + ...`). Additionally, information can pass through unchanged if a layer has nothing to add, so earlier signals aren't lost. Also, gradients can flow back through the shortcut during backpropagation, which keeps deep models from becoming hard to train, which is what makes stacking many layers practical.

## Mission 07: Bring It to Life

### Checkpoint evidence

- **Losses are finite and improve.** Training loss fell from 4.178 to 1.645 and validation loss from 4.175 to 1.819 over 1,500 steps (59 seconds on the T4).
- **Generation stays inside the context window.** `generate` crops the input to the last `block_size` characters at every step, and all samples ran without errors.
- **Temperature changes the samples.** Temperature 0.5 was more repetitive, and 1.3 produced more broken words.
- **The checkpoint saved successfully.** `lera_lm_checkpoint.pt` (4.4 MB) is in this repository. It contains the model weights, model config, vocabulary, prompt, loss history, and seed.
- **Base model, not a chatbot.** See question 3 below.

![Training and validation loss](mission_evidence/mission07_training_loss_curve.png)

![Checkpoint saved](mission_evidence/mission07_checkpoint_saved.png)

![Temperature 0.5 and 0.9](mission_evidence/mission07_temperature_05_and_09.png)

![Temperature 0.9 and 1.3](mission_evidence/mission07_temperature_09_and_13.png)

### Experiment

Stage 1 (random Transformer) and stage 2 (trained bigram):

![Stage 1 random and stage 2 bigram](mission_evidence/mission07_stage1_random_stage2_bigram.png)

Stage 3 (trained Transformer):

![Stage 3 trained Transformer](mission_evidence/mission07_stage3_trained_transformer.png)

For experiment 7, I generated text from the same "ROMEO:" prompt and seed (42) with a random Transformer, the trained bigram, and the trained Transformer. The random Transformer produced pure noise with no spaces or words. The bigram had spaces, line breaks, and a few word-like chunks; however, most words were garbled. The trained Transformer consistently produced speaker labels like "ROMEO:" followed by short lines and used real words like "wound" and "prince", though it still invented words like "thappy", which aren't real words. At temperature 0.5 it also repeated words (for example, "that that the"). Its final train and validation losses were 1.645 and 1.819, compared with about 2.5 for the bigram. Each stage improved the text, but the Transformer is still only predicting the next character, not understanding meaning.

### Questions

1. **What three questions must training answer? (What proves training worked?)**
   Training has to answer three questions: (1) Is the loss going down? (2) Is the validation loss improving too? (3) Does the generated text actually look better? For loss, my model fell from about 4.18 to 1.645 on training data. Regarding validation loss improvement, my model went from 4.175 to 1.819, which shows the model generalizes to text it hasn't trained on, not just memorizes. Validation improved more slowly than training, which could be an early sign of overfitting.

2. **What does temperature change, and what does it not change?**
   Temperature changes how the next character is sampled: low temperature makes the probabilities sharper, so the model picks the most likely characters (safer, more repetitive). High temperature flattens them, so the output is more varied and more error-prone. It doesn't change the model's weights or what the model learned. It only affects sampling at generation time. For example, in my runs there were repeated words at 0.5 ("that that the"), and 1.3 produced more broken words ("neweetss", "wulore").

3. **Why is this a base model, not a chatbot?**
   This is a base model, not a chatbot because it was only trained to predict the next character in Tiny Shakespeare by continuing text. It wasn't trained on instructions or conversations, so it can't follow a request or answer a question. If you give it a prompt, it just continues in Shakespeare's style (a chatbot would need extra training, like instruction tuning, on top of a base model).
