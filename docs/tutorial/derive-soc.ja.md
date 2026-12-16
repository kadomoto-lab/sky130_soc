# リファレンス設計から自分の SoC を始める

Undine のチュートリアル `docs/tutorials/derive-soc.ja.md` の草稿です。Undine に移すまでは sky130_soc の中に置きます(U5)。

このチュートリアルでは、空のプロジェクトからではなく、リファレンスプロジェクト
[sky130_soc](https://github.com/kadomoto-lab/sky130_soc) から新しい Tiny Tapeout アナログタイルを始めます。プロジェクトを
フォークし、最初からサインオフと Tiny Tapeout の事前チェックを通る空のタイルを作り、エージェントと一緒にブロックを一つずつ
足していきます。例は、`ua[0]` に 1.8 V のバッファを付けたバンドギャップ基準電圧源(`soc_tt_bgr`)です。

終わったときには、次のものがそろっています:

- 3 つの例題設計と同じパッケージバージョンを持つ、自分の sky130_soc のコピー。
- `tt_um_<you>_bgr` としてエクスポートされる 1x2 タイルを持つライブラリ `soc_tt_bgr`。
- クリーンなサインオフ、`tapeout/tt_um_<you>_bgr/` の TT リポジトリ、ローカルの TT 事前チェック 19/19。

変えるのは差分だけです。タイルのピン、ブロック、仕様です。枠、ピン、電源、チェック、エクスポート、事前チェックは
プロジェクトのキット(`kit/`)が受け持ちます。

<a id="before-you-start"></a>
## 始める前に

次のものが必要です:

- コミット `ae4d681`(#53 のマージ)以降の Undine と、sky130A PDK、検証ツール。[インストール](../getting-started/install.ja.md)
  を見てください。
- タイルにデジタルマクロがあるなら LibreLane(Docker イメージには入っていません)。
- `~/tapeout-deps` の下のテープアウト用の依存物(TT の事前チェックが使う 2 つ目の sky130A、tt-support-tools、
  ttsky-analog-template)。下のクローンの後、マシンごとに一度 `kit/tools/setup_tapeout_deps.sh` を実行します。
- Undine につながったエージェント([エージェントと作業する](agent.ja.md) を参照)と、動いている Undine サーバ。

キットのコマンドは、サーバのあるマシンで Undine の Python 環境の中で実行します。やり方はプロジェクトの `kit/README.md`
にあります。

<a id="1-fork-and-set-up-the-project"></a>
## 1. プロジェクトをフォークして準備する

GitHub で `kadomoto-lab/sky130_soc` をフォークし、そのフォークをプロジェクトのルートの下に、使いたい名前でクローンします:

```sh
git clone https://github.com/<you>/sky130_soc  $UNDINE_ROOT/my_soc
cd $UNDINE_ROOT/my_soc
git remote add upstream https://github.com/kadomoto-lab/sky130_soc
python3 kit/derive.py --project my_soc
```

`--project` は名前を `project.json` に書き、`undine git-setup`(このクローンで変更セットとマージが働くように)と
`undine pkg sync`(`undine.lock` が固定するとおりのパッケージ)を実行し、最後に `doctor` を実行します。doctor の報告で
失敗した行には、それぞれ直し方が書いてあります。きれいになるまで `python3 kit/derive.py doctor` を繰り返してください。

!!! note "例題は残しておく"
    例題は約 10 MB です。残しておけば、`git pull upstream` でテンプレートの修正を衝突なしに取り込めます。
    `derive.py drop LIB --yes` で一つ消せますが、その後の上流での変更は衝突するようになります。

<a id="2-make-a-blank-tile"></a>
## 2. 空のタイルを作る

```sh
python3 kit/derive.py new-tile soc_tt_bgr --blank --tiles 1x2 --top tt_um_<you>_bgr
```

これは変更セット「create soc_tt_bgr」を開き、`libs/soc_tt_bgr/tile.yaml`、`assemble.py`、`info.md` と README の骨組みを
書きます。キットのメッセージのとおり、まずこれらのファイルをコミットしてください。変更セットを適用するときに
プロジェクトがきれいな状態になります:

```sh
git add libs/soc_tt_bgr && git commit -m "soc_tt_bgr: blank tile"
```

それから Undine を開いて変更セットをレビューし、**Adopt**(採用)してください。Undine は変更セットを勝手に適用
しません。キットも同じです。

`tile.yaml` にはタイルの名前、ピン、ブロック、仕様が入っていて、座標は入っていません。`top_module` は Tiny Tapeout から
見える名前で、ライブラリのセルは自分の名前のままです。

<a id="3-prove-the-blank-tile"></a>
## 3. 空のタイルを確かめる

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml prepare
```

`prepare` は枠を描き、使わない出力をすべて一つの変更セットの中でタイしてから、「changeset N open: review and apply」と
言って止まります。Undine でそれを採用してから:

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml finish
```

`finish` はタイルのメタル接続をチェックし、チェックとサインオフ一式を実行し、バンドルをエクスポートし、
`tapeout/tt_um_<you>_bgr/` に TT リポジトリを作って事前チェックを実行します。`prepare` の変更セットがまだ開いている間は
実行を断ります。空のタイルなら数分で、19/19 で終わるはずです(見込みです。この手順はまだ新しいものです)。

<a id="4-check-the-idea-fits"></a>
## 4. アイデアが収まるか確かめる

`tile.yaml` を編集します。ブロック(`sky130_ana_ip/ana_bgr`、`sky130_ana_ip/ana_vbuf`)と、出力用の `ua[0]` です。続けて:

```sh
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml feasibility
```

1.8 V の TT アナログタイルに収まらないものを断ります。3.3 V の電源や 3.3 V のデバイス、面積に収まらないブロック、
ピンより多いネットです。意図から読み取るしかないもの、つまりチップの外に置くしかない部品(大きな低 ESR コンデンサ)と、
500 Ω のアナログピン越しのミリアンペアの負荷は、警告になります。警告も拒否と同じくらい重く受け止め、何かを描く前に
アイデアの方を直してください。

<a id="5-add-the-blocks-with-the-agent"></a>
## 5. エージェントとブロックを足す

たとえば、エージェントに「soc_tt_bgr にバンドギャップとバッファを加えて。ua[0] のバッファ後の基準電圧は 27 °C で
1.12〜1.18 V、500 Ω のアナログピンを駆動できること」と頼みます。エージェントはスキルのリファレンス `derive.md` に従います:

- 要求をあなたの言葉のまま `add_intent` で記録し、聞かずに仕様をゆるめることはしません。
- `python3 -m kit.tt libs/soc_tt_bgr/tile.yaml gen` を実行します。Tiny Tapeout のピンモデルを入れたテストベンチを書き、
  最上位の回路図と意図の初版を作ります(ディスク上のファイルなので `git diff` で見えます)。
- `sim-plan` を実行し、表示された `check_specs` の呼び出しを、スタンドインのものから先に、並べて走らせます。
- `assemble.py` に配置と配線を書き、`prepare` を実行して、どの変更セットをレビューすればよいかを伝えます。

あなたが各変更セットを採用し、エージェントが `finish` を実行します。キットとエージェントが書いたファイルは、差分を読んで
からコミットしてください。

<a id="6-post-layout-and-submission"></a>
## 6. レイアウト後の検証と提出

サインオフの後、エージェントはタイルを抽出し、`sim-plan` のレイアウト後の仕様を実行します。ここが時間のかかる部分です。
例題では、レイアウト後のシミュレーション 1 本がコーナーによって 15 分から 10 時間近くかかりました。表は `kit/README.md`
にあります。始める前に、どのコーナーが必要かを決めてください。

`tapeout/tt_um_<you>_bgr/` のリポジトリが、あなたの Tiny Tapeout プロジェクトに push するものです。その `README.md` には
各部分の出どころが書いてあります。Tiny Tapeout 側ですることは、エクスポートのバンドルの `SUBMIT.md`
(`tapeout/tt-sky130-analog/tt_um_<you>_bgr-<time>/SUBMIT.md`)に書いてあります。ローカルの事前チェックが通っても最終判断ではありません。決めるのは
Tiny Tapeout の GitHub Action です。

<a id="what-you-did"></a>
## やったこと

何も名前を変えずに設計を派生させました。フォークはロックと履歴を保ち、空のタイルは最初からクリーンで、変更はすべて
あなたがレビューした変更セットを通りました。後でリファレンスの修正を取り込むには:

```sh
git pull upstream master
```

Caravel の SoC なら、`python3 kit/derive.py new-soc LIB --like soc_cf_mcu` から始め、プロジェクトの `docs/caravel.md` を
読んでください。
