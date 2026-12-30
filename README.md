# interval-timer

流して使うインターバルタイマーの動画を、[HyperFrames](https://github.com/heygen-com/hyperframes) で作るコードです。
自由に使ってください。

できあがった動画:

- 30秒・5秒 × 100セット（60分）: https://youtu.be/jLumqEw5w4A
- 30秒・10秒 × 20セット（13分）: https://youtu.be/JS45R28rVpM
- 30秒・休憩なし × 10セット（5分）: https://youtu.be/oDmQb1HQsg4

既定の並びは、準備10秒 → WORK 30秒と INTERVAL 5秒の繰り返し → クールダウン1分30秒 → 終了画面5秒です。
最後の WORK の後は、INTERVAL を挟まずにクールダウンへ入ります。100セットで、動画がちょうど60分になります。

## 必要な物

- Python 3（追加のパッケージは要りません）
- Node.js 22.19 以上と FFmpeg（HyperFrames が使います）

## 使い方

```bash
git clone https://github.com/zun-tools/interval-timer.git
cd interval-timer

python3 build.py --sets 5
cd out/30-5x5
npx hyperframes check
npx hyperframes render --quality delivery -o timer.mp4
```

`--sets 100` で60分版になります。時間は秒で変えられます。

```bash
python3 build.py --sets 8 --work 20 --interval 10 --prepare 10 --cooldown 60 --end 5
```

休憩なし・クールダウンなしにするには、0 を渡します。

```bash
python3 build.py --sets 10 --interval 0 --cooldown 0
```

| ファイル | 中身 |
|---|---|
| `build.py` | 区間の並びを決めて、HyperFrames のプロジェクトを `out/` に作る |
| `template.html` | 画面。色と配置はここで変える |
| `cues.py` | 合図の音を計算で作る |

## 画面

- 上: 全体の時間（経過と残り）。右端の緑はクールダウンの分
- 中央: いまの区間の残りと、何セット目か

## 音

| 合図 | 形 |
|---|---|
| WORK の始まり | 短く2つ、上がる |
| INTERVAL の始まり | ゆっくり2つ、下がる |
| WORK の真ん中 | 小さく1つ、長めの余韻。左右の入れ替えなどに（`--no-half-cue` で消せる） |
| 変わり目の前 | 3・2・1。始まる前は高め、終わる前は低く小さく |
| クールダウンの始まり | 3つ、下がる |
| 完了 | 3つ上がって、和音 |

## 参考にした物

音と色の決め方は、下の文献を参考にしました。効果を保証する物ではありません。

- 音の立ち上がりを約20ミリ秒かけて丸くする、倍音を散らす、合図ごとにリズムを変える: Patterson, R. D. (1990) [Auditory warning sounds in the work environment](https://www.pdn.cam.ac.uk/system/files/documents/AuditoryWarningsAtWork_RSoc1990.pdf)
- 高い音を避ける、内容ごとに鳴らし方を変える: [高齢者に配慮したアクセシブルデザイン技術の開発と標準化](https://www.aist.go.jp/pdf/aist_j/synthesiology/vol01_01/vol01_01_p15_p23.pdf)（JIS S 0013 の紹介）
- 画面を赤で塗らない: Akers et al. (2012) [Visual color perception in green exercise](https://pubmed.ncbi.nlm.nih.gov/22857379/)
- あざやかさを抑える: Wilms & Oberfeld (2018) [Color and emotion](https://pubmed.ncbi.nlm.nih.gov/28612080/)
- 前半は経過、後半は残りを濃く出す: Koo & Fishbach (2012) [The Small-Area Hypothesis](https://doi.org/10.1086/663827)

## ライセンス

MIT
