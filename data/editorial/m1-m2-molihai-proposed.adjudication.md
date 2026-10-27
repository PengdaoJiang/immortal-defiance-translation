# “云厉海／莫厉海”窄修订裁决

## 锁定链

- producer task：`/root/m2_178_200_close_read`
- producer dossier：`data/editorial/m1-m2-molihai-proposed.producer.md`
  - SHA-256：`309CA62D4718D7BA99ED8166D06502385123BFC49984C24182B574BD8936728F`
- counter-review task：`/root/m2_m1_counter_refresh`
- counter-review dossier：`data/editorial/m1-m2-molihai-proposed.counter-review.md`
  - SHA-256：`19335E8E219AE5B0C4349D854EE45F732FC4140F0C289BF9FED7AE29658A2908`
- adjudicator task：`/root`
- 反审时 `data/editorial/patches.json` SHA-256：`17434D5317DD319F54D432FF7C649C35342769A7C5F4E8946EC73A91705E6C15`
- 反审时 `data/editorial/issues.tsv` SHA-256：`6BA0990EE1814EC28BF04D0EB348D2DD66711CF82D3F7ADC4CF0E9307689BD7D`
- 反审时 `data/editorial/issue-scopes.tsv` SHA-256：`3CF1E245F03F642EF93E2CE25E0583E719F73C79C87F3BB2A804DAD5D907FA4C`
- 不可变 baseline `仙逆.txt` SHA-256：`0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`

本裁决逐项核对了 producer 的连续人物链、counter-review 的反向挑战和不可变 baseline 中的精确锚。生产、反审、裁决由三个不同的真实 Codex task ID 承担。

## 文学裁决

SU-000530-P0012、P0014 与 P0026 属于同一场景中的同一左翼妖将：先与王林以十崩拳意交战，继而授予统领与一万妖兵，离场后又成为王林闭关时近指回想的对象。三处之间没有换人、换景或别名提示。把“云厉海”另立为人物，会无根据地制造一个与后文人物拥有同一官职、同一招式、同一对手及同一招揽行动的重影。

SU-000550-P0032 的同一行动链给出完整自称“我左翼妖将莫厉海”，SU-000552-P0059 至 P0060 又以“莫某／莫兄”排他锁定姓莫。全书只有当前三处连续“云厉海”，没有“又名／化名／本名”之类的别名机制；因此它不是可保留的作者性异称。

SU-000443-P0010 的“莫力海”是朱雀墓前肩有小猴、自报姓名的另一名老者，在官职、场景、关系和行动上均与古妖城左翼妖将断开。本裁决不修改“莫力海”，也不把两人合并。

## 明确处置

- `ISSUE-M1-M2-XSR-012`：`approved`。
- `PATCH-M1-M2-XSR-021`：接受；仅在 baseline L34188 把 `我左翼妖将云厉海，封你为古妖城统领` 改为 `我左翼妖将莫厉海，封你为古妖城统领`。
- `PATCH-M1-M2-XSR-022`：接受；仅在 baseline L34190 把 `云厉海看了王林一眼` 改为 `莫厉海看了王林一眼`。
- `PATCH-M1-M2-XSR-023`：接受；仅在 baseline L34202 把 `若这云厉海真的如此不开眼` 改为 `若这莫厉海真的如此不开眼`。
- 三条补丁均保持 `expected_occurrences=1`；不得扩大到“莫力海”、授职内容、期限、心理判断或任何邻句。

裁决 disposition 为 `accept-narrow-three-anchor-repair`。批准后必须从不可变 baseline 与正式补丁账重建中文 critical，并重新完成受影响 M1-V06-07、N0 首见所有权、N1 人物记录及其下游哈希锁定；旧锁不得静默沿用。
