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
