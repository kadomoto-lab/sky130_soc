# sky130_soc

[Undine](https://github.com/kadomoto-lab/undine-eda)(設計作業は AI エージェント、すべての変更のレビューと適用は人間)で、
[sky130_ip](https://github.com/kadomoto-lab/sky130_ip) のパッケージから作った、テープアウト直前の sky130 設計 3 つです。
Tiny Tapeout のアナログタイルとして 8 ビット SAR ADC と整数分周 PLL、ChipFoundry Caravel のユーザー領域に RV32I
マイコン。このリポジトリは**テンプレート**でもあります。フォークすれば、次の SoC はゼロからではなく差分だけで作れます。

このページは英語版 [README.md](README.md) の概要・ステータス・テンプレートとしての使い方・必要なものを訳したものです。
3 つの設計の結果表、作り方、レイアウト、制限事項、ライセンス、引用は英語版を見てください。数値は英語版と
`evidence/` が正です。

## ステータス(ありのまま)

- **どれも提出も製造もしていません。** シリコンも測定もなく、下の数値はすべてシミュレーションです。
- **「テープアウト直前」の意味**: 対象ターゲットの Undine サインオフスイートが、設計ごとに書いた例外を除いて合格
  (A と B: クリーン、免除なし。C: DRC 0、LVS 一致、Magic のアンテナ指摘 1 件を誤検出として受け入れ)。Tiny Tapeout の
  プリチェックがローカルで 19 項目すべて合格(A, B)。ChipFoundry のプリチェックがローカルで 16 項目すべて合格し、
  エクスポートしたツリーに対するその LVS も一致(C)。シャトル側の CI はまだ通していません。ローカルの TT
  プリチェックは Undine イメージの KLayout と Magic を使っており、TT の CI と同じ版ではありません。
- **シリコン前のシミュレーションのみ**で、コーナーは各表に書いてあります。回路図シミュレーションは tt / ss / ff x
  -40 / 27 / 125 C、ポストレイアウトはその一部です。
- **設計者(人間)が決めたこと**(結果はこれに依存します):
  - SAR: DC 精度の仕様 s3 は、コード 17 と 240 の **2 点校正をした後**の誤差です。校正なしで約束するのは 2 LSB(s4)。
    ゲイン誤差の主因はパッケージの C-DAC 自身のトッププレート寄生で、ピンのインピーダンスはどのみちベンチで校正して
    取り除く必要があるためです。
  - SAR: ポストレイアウトは 9 コーナーのうち 5 つ(tt 27 C、ss / ff x -40 / 125 C)。1 本 1.5〜10 時間かかります。
  - SAR: C-DAC の VREFN は設計上 VGND につないでいます。
  - PLL: 対応する基準クロックは 6.9〜9.5 MHz。ロック時間 10 us の目標は回路図だけのもので、ポストレイアウトでは
    この範囲のどこでもロックしますが、低温では遅くなります。
  - MCU: Magic のアンテナ指摘 1 件(`wire227/A`)は Magic のチェックの誤検出として受け入れています(ライブラリの
    README に解析。OpenROAD のチェックと cf-precheck は合格)。
- **ライブラリごとのビルド方法。** TT の 2 タイルはどちらもキット(`kit.tt` の `prepare` / `finish`)で作ります
  (旧スクリプトは削除済み)。どちらも 2026-12-14 に実ライブラリでキットの `finish` を実行しました:
  - **SAR**(cs-ea795a 適用後): サインオフ 8/8 fresh、TT プリチェック 19 / 19、新しいエクスポートは公開版と 38 層で
    XOR 差分なし(レイアウトは変わらないので、ポストレイアウトの再実行は不要)。
  - **PLL**(cs-89c4f4 適用後。タイルセルは `tt_pll`、TT 名は `tt_um_kadomoto_pll` のまま): サインオフ 8/8 fresh、
    TT プリチェック 19 / 19、42 層で XOR 差分なし。tt 27 C のポストレイアウトのロックシミュレーションも公開値と同じ
    ロック時間です(`evidence/soc_tt_pll/derive-proof.json` の `switch`)。

  `tapeout/tt_um_kadomoto_sar8/` と `tapeout/tt_um_kadomoto_pll/` はキットが作ったリポジトリです。MCU は独自の方法で、
  キットの Caravel スクリプトと Undine の Caravel エクスポートを使います。キットが各タイルを作り直せることを確かめた
  スクラッチのコピー `soc_tt_sar_k` と `soc_tt_pll_k`(`scratch: true`)は削除済みです。

  | ライブラリ | ビルド |
  |---|---|
  | `soc_tt_sar` | `kit.tt`(`libs/soc_tt_sar/tile.yaml` とそのフック。キットの finish 2026-12-14、`evidence/soc_tt_sar/derive-proof.json` の `real_finish`) |
  | `soc_tt_pll` | `kit.tt`(`libs/soc_tt_pll/tile.yaml` とそのフック、セル `tt_pll`、TT 名 `tt_um_kadomoto_pll`。キットの finish 2026-12-14、`evidence/soc_tt_pll/derive-proof.json` の `switch`) |
  | `soc_cf_mcu` | 独自: `kit/caravel`, `kit/fw`(LibreLane のフローは `flows/`、設定は `libs/soc_cf_mcu/cf.env`) |

## テンプレートとして使う

テンプレートはこのリポジトリそのもの(フォークする)で、例どうしで共通の部分は `kit/` の小さなキットに、設計ごとに
ライブラリが 1 つです。詳細は [`kit/README.md`](kit/README.md)、手順を追うには Undine のチュートリアル
(TODO(link): `derive-soc.md`、Undine のドキュメントに入り次第リンクします)を見てください。

```
git clone https://github.com/<you>/sky130_soc  $UNDINE_ROOT/my_soc
cd $UNDINE_ROOT/my_soc
python3 kit/derive.py --project my_soc            # 名前、git-setup、pkg sync、最後に doctor
python3 kit/derive.py new-tile soc_tt_bgr --blank --tiles 1x2 --top tt_um_alice_bgr
#   -> チェンジセット "create soc_tt_bgr" を開く。Undine でレビューして適用する
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml prepare   # 空のタイル: 枠とタイ -> チェンジセットが開く。適用する
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml finish    # チェック、サインオフ、エクスポート、プリチェック 19/19
# あとはブロックを 1 つずつ: tile.yaml(ピン、ブロック、マクロ)、assemble.py(配置、配線)、仕様(add_intent)
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml feasibility
python3 -m kit.tt libs/soc_tt_bgr/tile.yaml sim-plan  # エージェントが実行する check_specs の呼び出しを出力
```

キットはチェンジセットを自分では適用しません。レイアウトやライブラリの変更はすべて、あなたの適用を待ちます
(Undine のレビューの段階)。キットが生成するファイルには「生成物、編集しない」のヘッダーとハッシュが付きます。
設計に属するファイル(トップの回路図、その仕様、コア)は一度だけ書かれ、その後はチェックされるだけです。

**TT のアナログタイルに入るもの。** キットの `feasibility` は入らない設計を断ります。対応するのは 1.8 V の
テンプレートだけ(3.3 V 電源も g5v0d10v5 デバイスも不可)。アナログピンは約 500 Ω と数 pF を通るので、`ua` 越しの
低 ESR 外付けコンデンサや mA の負荷は不可。オンチップのコンデンサは面積を食います(MIM で 1 nF あたり約 0.5 mm^2)。
ブロックはタイル(1x2 で約 161 x 225 um)に収まること。ネットはピン(`ui` 8、`uo` 8、`uio` 8、`ua` 6)に収まること。
バンドギャップと 1.8 V バッファは入りますが、外付けコンデンサの要る LDO は入りません。

| 手順 | 誰が | 時間 |
|---|---|---|
| 派生(`new-tile`)、適用 | キット、人間 | 数秒 |
| 空タイルの確認(`prepare`、適用、`finish`) | キット、人間 | 数分 |
| 編集: ピン、ブロック、マクロ、配置、仕様 | 人間 + エージェント | 設計次第 |
| `feasibility`、`gen` | キット | 数秒 |
| シミュレーション(`sim-plan` をエージェントが実行) | エージェント | 回路図 1 巡 0.5〜2 時間 |
| `prepare`(ブロック、マクロ、組み立てを 1 つのチェンジセットで)、適用 | キット / エージェント、人間 | 約 1 分 + LibreLane |
| `finish`(接続、チェック、サインオフ、エクスポート) | キット / エージェント | 数分 |
| ポストレイアウトの抽出とシミュレーション | エージェント | 1.5〜10 時間 |
| `repo`、`precheck` | キット | 数分 |

安い部分は LibreLane を除いて 10 分ほどの見込み(空のタイルではまだ測っていません)。クリティカルパスはシミュレーションなので、まずスタンドインで回し、
長いポストレイアウトは早めに投げてください。Caravel の設計(`kit/derive.py new-soc LIB --like soc_cf_mcu`)には、
汎用スクリプト(パッド表、ピン、境界 SDC、行の島、STA、ゲートレベルと Caravel のシミュレーション、プリチェック)が
あります。`kit/README.md` を見てください。

## 必要なもの

- **Undine**: コミット `ae4d681` 以降(`kit/env.py` の `MIN_UNDINE`。Undine の PR #42〜#53 を含む最初のタグ付き
  リリースが出ればそれ)。`python3 kit/derive.py doctor` が確認し、足りないものを名指しします。
- **PDK**: open_pdks コミット `8afc8346` の sky130A を ciel で(`undine pdk fetch`)。
- **パッケージ**: sky130_ip の `sky130_ana_ip` と `sky130_dig_ip` を `undine pkg sync` で。
- **テープアウト用ツール**: `kit/tools/setup_tapeout_deps.sh` が `~/tapeout-deps`(`TAPEOUT_DEPS`)に、`kit/env.py`
  が固定するコミットで取ってきます。TT プリチェック用の 2 つ目の sky130A ビルド `0536d02d`(DRC デッキが新しく、
  MR_licon.SP.6 のように Undine の使うビルドにない規則があるため、Undine で合格して TT の CI で落ちることがある)、
  tt-support-tools と ttsky-analog-template、Caravel のユーザープロジェクトテンプレートと mgmt_core_wrapper、
  golden の Caravel GDS、cf-precheck とプリチェック用 PDK ビルド、MCU のファームウェア用の RISC-V GCC
  (`rv32i_zicsr` 対応の `riscv*-elf-gcc`)。
- **コンテナイメージ**: プリチェックと LibreLane のイメージは `kit/env.py` でダイジェスト固定。
- **Undine のイメージの中では**(このプロジェクトを同梱した後): 閲覧、DRC / LVS、シミュレーション、サインオフ、
  エクスポートは動きます。LibreLane、プリチェック、Caravel のシミュレーション、RISC-V GCC は動きません。
  ファームウェアの hex ファイルをコミットしてあるので、MCU の RTL シミュレーションは動きます。

## その他

[3 つの設計](README.md#the-three-designs)、[作り方](README.md#how-it-was-built)、
[リポジトリの構成](README.md#repository-layout)、[制限事項](README.md#limitations)、
[ライセンスと帰属](README.md#license-and-attribution)、[引用](README.md#citing)は英語版にあります。
