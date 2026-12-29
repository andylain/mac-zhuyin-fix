# mac-zhuyin-fix

Mac 內建的注音一直選錯字？「一致」變「醫治」、「置中」變「志中」、「對齊」變「對其」。它可能是把錯的詞學起來了。這個小工具可以查它記錯了什麼，再改成對的。

Fix wrong words learned by the built-in Zhuyin (Bopomofo) input method on macOS. See [English](#english) below.

> **測試版，非官方工具**，和 Apple 無關。它會直接修改注音的學習詞庫，目前只在一台 Mac（macOS 27.3）上試過，不保證有效。每次修改前都會自動備份。

圖文教學：[Mac 注音一直選錯字？把它學壞的詞改回來](https://blog.andylain.com/2026/12/mac-zhuyin-fix.html)

## 為什麼會這樣

內建注音會記住你送出的詞。選錯字沒注意就送出，它會以為那是你要的，下次更容易跳出來。

實際修的時候發現，**只刪掉錯的詞不夠，之後還是會出現；把錯的改成對的比較有效**，所以這個工具用改的。

## 先確認

- 用的是 Mac 內建的「注音」輸入法。其他輸入法、拼音、倉頡都不適用
- 有 `python3`。在「終端機」輸入 `python3 --version`，沒有的話 Mac 會問你要不要安裝
- 正在打的字先送出，修改時注音會重新啟動

## 使用

下載工具：

```bash
curl -fsSL https://raw.githubusercontent.com/andylain/mac-zhuyin-fix/main/scripts/zhuyin.py -o ~/Downloads/zhuyin.py
```

**1. 先查**（只看不改）

```bash
python3 ~/Downloads/zhuyin.py check 醫治 一致
```

**2. 看會改到哪些**（還不會改詞庫，注音也不會重啟）

```bash
python3 ~/Downloads/zhuyin.py fix 醫治=一致 --dry-run
```

**3. 真的改**

```bash
python3 ~/Downloads/zhuyin.py fix 醫治=一致
```

一次可以改很多組：`fix 醫治=一致 志中=置中`。左邊是錯的，右邊是對的，兩個詞要**同音、字數相同**。

改完打幾個字試試。注音在打字時才會重新啟動，打不出來的話，切到英文再切回來；還是不行就登出再登入。

### 避開正常的詞

「對其」也會出現在「對其他人」裡，用 `--keep` 告訴它不要動：

```bash
python3 ~/Downloads/zhuyin.py fix 對其=對齊 --keep 對其他,對其中,對其實 --dry-run
```

真的常打「醫治」的人，就不要把它改成「一致」。

### 還原

備份放在 `~/Library/Application Support/zhuyin-backup/`，修改時畫面會顯示檔名。

```bash
python3 ~/Downloads/zhuyin.py restore "備份檔的位置"
```

還原會回到備份當時的樣子，之後新學的詞會不見。

## 看結果怎麼判斷

| 錯的詞 | 怎麼辦 |
| --- | --- |
| 有紀錄 | 它記錯了，用 `fix` 改 |
| 0 筆 | 是輸入法自己猜錯的，改詞庫沒有用 |

剛打的字可能還沒存進檔案，所以 `check` 的數字會慢一點。

## 平常怎麼避免

- 選錯時先按 `↓` 選對的，再送出
- 連著前後文一起打，例如「文字置中」，通常比單獨打「置中」準
- 不要為了測試一直把錯字打出來，它會再學一次

## 隱私

詞庫裡是你平常打過的詞和句子。這個工具不會連網，也不會上傳任何東西。**回報問題時，請不要附上詞庫或備份檔。**

## 給 Claude Code 用

這個 repo 也是一個 skill，裝好後跟 Claude 說「注音一直把一致打成醫治」就可以：

```bash
git clone https://github.com/andylain/mac-zhuyin-fix ~/.claude/skills/mac-zhuyin-fix
```

## English

macOS's built-in Zhuyin input method learns from what you commit, including mistakes. This script finds wrong words in its learned-phrase database and replaces them with the right ones.

**Beta and unofficial.** It edits an undocumented Apple database and has only been tried on one Mac running macOS 27.3. It backs up the database before every change and makes no network requests.

```bash
python3 zhuyin.py check 醫治 一致             # look up, read-only
python3 zhuyin.py fix 醫治=一致 --dry-run     # preview
python3 zhuyin.py fix 醫治=一致               # wrong=right, then restarts the input method
python3 zhuyin.py restore "/path/to/backup.db"
```

Both words must have the same pronunciation and length. Use `--keep` to protect normal phrases that contain the wrong word. If the wrong word has 0 entries, the input method is guessing rather than remembering, and this tool can't help. The database contains things you have typed, so never attach it to an issue.

## 授權 License

[MIT](LICENSE)。由[安迪連](https://blog.andylain.com/)和 Claude 一起做的。
