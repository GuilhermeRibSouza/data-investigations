# Solution to Case 09

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The code below is one possible path. If yours reaches the same answers, it is also right. Run it in order, because each mission uses what came before.

## Mission 1: get to know the files

```python
import matplotlib.pyplot as plt
import pandas as pd

paper = pd.read_csv("paper_votes.csv")
tablet = pd.read_csv("tablet_votes.csv")
entries = pd.read_csv("entries.csv")
results = pd.read_csv("results.csv")
notes = pd.read_csv("notes.csv")
statements = pd.read_csv("statements.csv")

print(paper.shape, tablet.shape)
print(paper.head(3))
print(tablet.head(3))
```

```text
(385, 3) (507, 3)
     ballot         date_time              pie
0  SAT-0275  10/10/2026 15:27           Cherry
1  SUN-0061  10/11/2026 10:46  Cinnamon Banana
2  SUN-0130  10/11/2026 11:48   LEMON MERINGUE
       code           sent_at            vote
0  FRI-0001  09/10/2026 10:00   LIBRARY PEACH
1  FRI-0008  09/10/2026 10:10     Maple Pecan
2  FRI-0009  09/10/2026 10:12  Cinnamon Apple
```

There are 385 paper slips and 507 votes sent from the tablet. The columns hold the same things but under **different names**. The names of the pies vary in capital letters, spaces and spelling. And the first ballot on the tablet is from Friday, October 9, with the date written as `09/10`.

| Fact | Accusation or opinion |
|---|---|
| There are votes dated November (Frank) | Someone added them afterward (Frank) |
| Walter and Dorothy have been friends for 30 years | That is why he favored her (Frank) |
| Walter didn't join similar names | |

## Mission 2: the November votes

Read everything with the month first, as Frank did:

```python
for table, column in [(paper, "date_time"), (tablet, "sent_at")]:
    like_frank = pd.to_datetime(table[column], format="%m/%d/%Y %H:%M")
    print(like_frank.dt.date.value_counts().sort_index())
```

```text
date_time
2026-10-09    120
2026-10-10    112
2026-10-11    153
Name: count, dtype: int64
sent_at
2026-09-10    126
2026-10-10    212
2026-11-10    169
Name: count, dtype: int64
```

The paper votes are fine. On the tablet, there are 169 votes from November, but also 126 **from September**, before the fair even existed. Frank saw only half of the problem.

And the day is always **10**: September 10, October 10, November 10. That 10 isn't the day, it's the month. The tablet writes **the day first**: 09/10, 10/10 and 11/10.

```python
paper["moment"] = pd.to_datetime(paper["date_time"], format="%m/%d/%Y %H:%M")
tablet["moment"] = pd.to_datetime(tablet["sent_at"], format="%d/%m/%Y %H:%M")
```

Now to prove it. The ballot code carries the day it was handed out and doesn't depend on the tablet's clock:

```python
tablet["code_day"] = tablet["code"].str[:3]
tablet["day"] = tablet["moment"].dt.day
print(tablet.groupby(["code_day", "day"]).size())

print(tablet["moment"].dt.hour.min(), tablet["moment"].dt.hour.max())
```

```text
code_day  day
FRI       9      126
SAT       10     212
SUN       11     169
dtype: int64
10 16
```

With the right format, all 507 tablet votes match their code, with no exceptions. The 169 "from November" all have ballots from Sunday, October 11. And everything was sent between the 10 a.m. hour and the 4 p.m. hour, while voting was open. **No vote was added afterward.**

## Mission 3: redo Walter's count

```python
paper["source"] = "paper"
tablet["source"] = "tablet"
tablet = tablet.rename(columns={"code": "ballot", "vote": "pie"})

columns = ["ballot", "moment", "source", "pie"]
votes = pd.concat([paper[columns], tablet[columns]], ignore_index=True)

votes["name"] = (votes["pie"].str.strip().str.lower()
                 .str.replace(r"\s+", " ", regex=True))

print(len(paper), len(tablet), len(votes))
print(votes["pie"].nunique(), votes["name"].nunique())
print(votes["name"].value_counts().head(5))
```

```text
385 507 892
127 28
name
cinnamon apple     133
maple pecan        129
spiced pumpkin      78
lemon meringue      71
cinnamon banana     70
Name: count, dtype: int64
```

The five numbers match `results.csv`. **Walter did the math he said he did.** A simple cleanup already cut the 127 spellings to 28, but that is still far too many for ten pies.

## Mission 4: one code, one vote

```python
votes = votes.sort_values("moment")
votes["repeated"] = votes.duplicated(subset="ballot")
print(votes["repeated"].sum())

votes["period"] = votes["moment"].dt.strftime("%m/%d %H:00")
print(votes[votes["repeated"]].groupby(["source", "period"]).size())
```

```text
58
source  period     
paper   10/10 12:00     1
        10/10 15:00     1
        10/11 14:00     1
        10/11 15:00     1
tablet  10/09 11:00     1
        10/09 12:00     1
        10/10 14:00    28
        10/10 15:00    23
        10/10 16:00     1
dtype: int64
```

There are 58 repeated votes, and 52 of them were sent from the tablet on Saturday, from 2 to 4 p.m. Helena wrote down why: the internet was slow, and people pressed "Send" again. The other six are from visitors who voted **both on the tablet and on paper**.

```python
valid = votes[~votes["repeated"]]
print(valid["name"].value_counts().head(3))
```

```text
name
maple pecan       116
cinnamon apple    113
spiced pumpkin     74
Name: count, dtype: int64
```

If this were the only problem, **Frank** would win by three votes.

> **The traps:**
> - **Looking for identical rows.** The second one is usually a minute or two later. Only nine of the 58 repeats have the same code, time and name.
> - **Looking for the same vote at the same time, without checking the code.** That marks 32 rows, and 23 of them are from different people who voted for the same pie in the same minute.
> - **Forgetting to sort.** Without it, the paper vote comes before the tablet vote, and four codes count the second vote instead of the first.

## Mission 5: who is who

```python
votes["clean_name"] = votes["name"].str.replace(r" pie$", "", regex=True)
entries["clean_name"] = entries["pie"].str.lower()

matching = votes.merge(entries[["clean_name", "number"]], on="clean_name",
                       how="left", indicator=True)
unmatched = matching[matching["_merge"] == "left_only"]
print(unmatched["clean_name"].value_counts())
```

```text
clean_name
library peach     47
ruth's            35
cinamon apple      6
peach              5
carmel apple       5
ginger peech       5
spiced pumkin      5
lemon merangue     4
maple-pecan        4
libary peach       3
Name: count, dtype: int64
```

Ten names have no match:

| Written on the vote | Pie | Evidence |
|---|---|---|
| `cinamon apple`, `carmel apple`, `ginger peech`, `spiced pumkin`, `lemon merangue` | the same one, spelled right | One wrong or missing letter, and only one entry fits |
| `maple-pecan` | maple pecan | Only the hyphen is different |
| `library peach`, `libary peach` | ginger peach | Helena wrote that sign for pie number 3, which arrived without one |
| `ruth's` | ginger peach | The librarian sent everyone who asked for Ruth's pie to table number 3. Ruth Ellison is the only Ruth in the contest |
| `peach` | **there is no way to know** | There were two peach pies. Not even June can tell |

```python
same_names = {
    "cinamon apple": "cinnamon apple",
    "carmel apple": "caramel apple",
    "ginger peech": "ginger peach",
    "spiced pumkin": "spiced pumpkin",
    "lemon merangue": "lemon meringue",
    "maple-pecan": "maple pecan",
    "library peach": "ginger peach",
    "libary peach": "ginger peach",
    "ruth's": "ginger peach",
}
votes["right_pie"] = votes["clean_name"].replace(same_names)
print(votes["right_pie"].nunique())
```

```text
11
```

Eleven names: the ten pies and the `peach` with no owner.

> **Cleaning too much is also a mistake.** Joining everything with "peach" adds June's votes to Ruth's, and still misses the 35 for "Ruth's pie", which don't mention the fruit. Joining everything with "apple" mixes up Dorothy **Hayes**, of the cinnamon, and Dorothea **Hays**, of the caramel.

## Mission 6: the result

```python
valid = votes[~votes["repeated"]]
pies = entries.rename(columns={"clean_name": "right_pie"})
final = valid.merge(pies[["right_pie", "contestant"]], on="right_pie", how="left")

print(len(valid), len(final))
print(final["contestant"].value_counts(dropna=False))
```

```text
834 834
contestant
Ruth Ellison     131
Dorothy Hayes    124
Frank Cole       123
Sam Porter        83
Lucille Grant     74
Beatriz Lima      71
Henry Wu          66
Dorothea Hays     57
Nora Fields       52
June Ellis        48
NaN                5
Name: count, dtype: int64
```

**Ruth Ellison won, with 131 votes.** Dorothy had 124, and Frank, 123. The five without a contestant are the ones for `peach`. Ruth wasn't even among the top five in the official result.

```python
final["written_as"] = "another name"
final.loc[final["name"] == final["right_pie"], "written_as"] = "entry name"

parts = final.pivot_table(index="contestant", columns="written_as", values="ballot",
                          aggfunc="count", fill_value=0)
parts["total"] = parts["entry name"] + parts["another name"]
parts = parts.sort_values("total", ascending=False)
print(parts.head(3))

parts[["entry name", "another name"]].plot(kind="bar", stacked=True)
plt.title("Valid votes for each contestant")
plt.xlabel("")
plt.ylabel("Votes")
plt.show()
```

```text
written_as     another name  entry name  total
contestant                                    
Ruth Ellison             88          43    131
Dorothy Hayes            11         113    124
Frank Cole                7         116    123
```

![Stacked bar chart: Ruth has the highest total, and two thirds of her votes use another name](images/mission-6.png)

Every contestant has some votes with another name. For Ruth, they are **two out of three**: 88 of 131. Her pie was known by three names: 47 votes for "ginger peach", 49 for "library peach" and 35 for "Ruth's pie".

## Mission 7: what if we had stopped earlier?

```python
def count(table, column):
    totals = table[column].value_counts()
    return totals[["cinnamon apple", "maple pecan", "ginger peach"]]

scenarios = pd.DataFrame({
    "official result": count(votes, "name"),
    "only without repeats": count(valid, "name"),
    "only names joined": count(votes, "right_pie"),
    "both corrections": count(valid, "right_pie"),
})
print(scenarios.T)
```

```text
                      cinnamon apple  maple pecan  ginger peach
official result                  133          129            46
only without repeats             113          116            43
only names joined                145          136           136
both corrections                 124          123           131
```

| Situation | Who would win |
|---|---|
| Official result | Dorothy |
| Only without repeats | Frank |
| Only names joined | Dorothy |
| Both corrections | **Ruth** |

**Half a correction can be just as wrong as none.** Anyone who stopped at the first one they liked could "prove" a win for Dorothy or for Frank.

And what if the board threw out the November votes?

```python
from_sunday = (votes["source"] == "tablet") & (votes["moment"] >= "2026-10-11")
print(from_sunday.sum())
print(count(votes[~from_sunday], "name"))
```

```text
169
name
cinnamon apple    113
maple pecan       102
ginger peach       40
Name: count, dtype: int64
```

With Walter's count, Dorothy would stay ahead, and 169 real votes sent on Sunday would go in the trash. Worse: the ones "from September", with the same problem, would still be there.

And with both corrections?

```python
remaining = votes[~from_sunday]
print(count(remaining[~remaining.duplicated(subset="ballot")], "right_pie"))
```

```text
right_pie
cinnamon apple    105
maple pecan        96
ginger peach      105
Name: count, dtype: int64
```

**A tie** between Ruth and Dorothy, with 105 votes each. Throwing votes out would erase Ruth's win.

> **The order changes the result.** Removing the repeats first and throwing out November afterward gives 105 to 104 for Ruth. The difference comes from people who voted on the tablet and then on paper, on Sunday. If the tablet vote is thrown out first, the second vote starts to count, against the fair's rule.

## Mission 8: the verdict

### Did Walter cheat?

Removing the repeats took 21 votes from Dorothy, more than from anyone else. It looks suspicious. But compare the **proportion**, only during the slow internet:

```python
slowdown = votes[(votes["source"] == "tablet")
                 & (votes["moment"] >= "2026-10-10 14:00")
                 & (votes["moment"] <= "2026-10-10 16:00")]

rate = slowdown.groupby("right_pie").agg(sent=("repeated", "count"), repeated=("repeated", "sum"))
rate["voters"] = rate["sent"] - rate["repeated"]
rate["percentage"] = (100 * rate["repeated"] / rate["voters"]).round()
print(rate.sort_values("voters", ascending=False))
```

```text
                   sent  repeated  voters  percentage
right_pie                                            
cinnamon apple       51        19      32        59.0
maple pecan          29        11      18        61.0
ginger peach         13         5       8        62.0
spiced pumpkin       10         4       6        67.0
lemon meringue        8         3       5        60.0
caramel apple         6         2       4        50.0
cinnamon banana       7         3       4        75.0
cherry                6         2       4        50.0
blueberry             4         1       3        33.0
peaches and cream     5         2       3        67.0
```

Out of every hundred voters for Dorothy in those two hours, 59 sent their vote again. For Frank, 61. For Ruth, 62. For the others, the numbers vary more because there are few voters. **The error hit everyone in the same way.** Dorothy had more repeats because she had more voters at that time: that was when her choir arrived.

> **Did you find 18 repeats for Dorothy instead of 19?** One of them arrived at exactly 4:00 p.m. If your filter stops before that, the proportion is 56%, and the conclusion is the same.

This is the main evidence. Other facts support it:

- The count Walter published is exactly the one he described.
- The codes and times of the 507 tablet votes match the voting period.
- From 2:05 to 4 p.m., he was **on stage**, according to Helena. That covers the time when the votes were sent, but not what came later, when he was alone with the files. So the alibi isn't enough by itself.

Nothing in the data points to cheating. But Walter did make two mistakes: he didn't apply the code rule, and he only mentioned the similar names once the feud had started.

### Is the result solid?

Ruth has seven more votes than Dorothy. Only five were left without an owner, and they belong to a peach pie: either Ruth's or June's, which has 48. **No way of splitting them changes the winner.**

And what if one of the name matches were wrong? Without the 35 votes for "Ruth's pie", she would have 96. Without the 49 for the "library" one, 82. In both cases, she would lose. That is why these two matches need proof, not a hunch. Both have it: Helena's note, written on Friday before the first vote, and the librarian's statement.

## Model conclusion

> **The November votes:** they are from Sunday, October 11. The tablet wrote the day before the month. The proof is the ballot code, which matches the right date on all 507 tablet votes.
>
> **Who won:** Ruth Ellison, with 131 votes. Dorothy had 124, and Frank, 123.
>
> **What each correction changed:** removing the 58 repeated votes would put Frank ahead. Joining the names would keep Dorothy there. Only the two together give the right result.
>
> **Matched names:** the ones that differ only by a misspelling, a hyphen or the ending "pie". "Library Peach", because of the sign Helena made. "Ruth's Pie", because of the librarian's statement and the list of entries.
>
> **Votes with no owner:** five, with just "peach". They don't change the winner in any case.
>
> **About Walter:** there is no sign of cheating. The repeats hit every pie in a similar proportion, and his count can be reproduced. He was wrong not to apply the code rule and not to mention the similar names right away.
>
> **What the data does not show:** anyone's intentions. It also doesn't say whether a file was changed after the fair, whether a visitor took more than one ballot or whether whoever typed in the slips made a mistake.
>
> **Confidence:** high on the dates and the repeats, which have direct proof. Also high on the win, which depends on two well-documented matches.
>
> **Recommendation:** correct the result and cancel nothing. Next year, replace the written name with the pie's **number**, accept only one vote per code and check the tablet's date before voting opens.

## Epilogue

On Tuesday, the board listened to everything in silence. Frank was the first to speak. He said that he had counted November but hadn't counted September, and he held out his hand to Walter.

Dorothy was already on her feet. She took the blue ribbon off her coat, crossed the street to the library and pinned it on Ruth's apron. Ruth was putting books back on the shelf, with a bucket beside her to catch the drip.

"But I wasn't even in the top five," said Ruth.

"Yes, you were," Dorothy answered. "Three times."

The roof was finished in December. At the opening, there were three ginger peach pies, each with a different sign. They were all the same, and they were all gone by the end.

## What to take away from this case

- **A strange date calls for a question about the format, not about the culprit.** Before accusing anyone, see who wrote the date and how.
- **Look for proof that doesn't depend on the suspicious data.** The ballot code confirmed the day without using the tablet's clock.
- **Cleaning data means making decisions.** Every name match needs evidence, written down beside it.
- **Cleaning too little is wrong, and so is cleaning too much.** Similar names can belong to different people.
- **Don't stop at the correction you like.** Halfway through, the cleanup elected the wrong person.
- **Compare proportions before seeing favoritism.** Whoever has more votes also has more errors.
- **Say what was left unanswered, and measure whether it matters.** Here, five votes didn't.
