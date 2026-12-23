# 来源、授权与署名

发布账号为[HlG4399](https://github.com/HlG4399/hatcher-at-companion). 2026-12-23调整分册编排与措辞, 增加分册署名, 改为在读者本机提取教材标题, 并核对题号和许可来源.

## 补编的授权范围

Hatcher 代数拓扑学习补编按文件用途分别授权. 下表只适用于项目贡献者有权许可的部分. 各项具体权利和义务以所附许可证全文为准.

| 文件 | 适用许可 |
| --- | --- |
| `merge.py`、`local_material.py`、`make_release.py`、`test_project.py` | [AGPL-3.0-only](LICENSE) |
| `layout/*.json`、`requirements.txt`、`.gitattributes`、`.gitignore` | [AGPL-3.0-only](LICENSE) |
| `supplements/notes.pdf`、`supplements/proofs.pdf`、`supplements/solutions.pdf`的原创部分 | [CC-BY-SA-4.0](LICENSE-CONTENT) |
| `layout/navigation.pdf`的原创图层、`README.md`、`INDEX.md`、`layout/README.md`和本文的原创部分 | [CC-BY-SA-4.0](LICENSE-CONTENT) |

`LICENSE`和`LICENSE-CONTENT`收录许可证原文, 各自保留原有声明. `assets.sha256`是文件校验清单, `input/.gitkeep`用于保留空目录. 项目不对单纯的校验值、页码、题号或公有领域内容主张额外权利.

同一原创标题可同时出现在分册与程序配置中. 在项目贡献者有权许可的范围内, 分别按所在文件的许可使用. 教材来源的内容不因出现在配置文件中而获得开放授权. 如果将只按CC BY-SA 4.0发布的材料改编后用于代码, 请核对[兼容许可清单](https://creativecommons.org/compatible-licenses/). 清单列出了GPL第3版, 本项目使用的AGPL第3版未列入其中.

## 代码和排版配置

Copyright (c) 2026 Hatcher 代数拓扑学习补编项目贡献者. 本声明限于依法享有权利的原创贡献. 本项目按现状提供, 具体无担保及责任限制见所附许可证.

项目代码及排版配置采用[GNU Affero General Public License第3版全文](LICENSE) (`AGPL-3.0-only`), 仅限第3版. 分发时请保留适用的版权、许可与无担保声明, 随附许可证, 并按协议提供相应源代码. 分发修改版时请显著注明修改内容和日期, 按同一许可证授权受其约束的整体作品.

如果修改程序并让用户通过网络与修改版交互, 请按[第13条](https://opensource.org/license/agpl-3-0)向这些用户显著提供免费获取该版本相应源代码的途径. 单纯在本机运行脚本不会要求读者公开原书或输出文件.

项目依赖[PyMuPDF 1.28.2](https://pypi.org/project/pymupdf/1.28.2/), 由使用者另行安装. 该库由Artifex按[GNU AGPL第3版或商业许可](https://artifex.com/licensing)提供. 项目不授予第三方软件的商业许可证.

## 增补材料和文档

原创内容采用[知识共享署名-相同方式共享4.0国际许可协议](LICENSE-CONTENT) (`CC-BY-SA-4.0`). 在遵守协议的前提下, 可以复制、分享和改编, 包括商业使用.

分享时请保留已有署名、版权和许可等适用声明, 提供许可文本或链接, 在合理可行时附上原材料链接. 修改过的内容请标明改动并保留已有修改说明. 分享改编作品时, 对你的贡献采用相同许可、具有相同许可要素的后续版本或[兼容许可](https://creativecommons.org/compatible-licenses/). 不得暗示项目贡献者或教材权利人为改编版本背书.

单独分享分册时, 可把下列署名放在分册说明或随附文档中, 并按实际情况补充来源链接和修改说明.

> 选自[《Hatcher 代数拓扑学习补编》](https://github.com/HlG4399/hatcher-at-companion), 由项目贡献者整理, HlG4399发布. 许可采用[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). 第三方材料除外.

增注、证明思路和习题条目由Claude辅助撰写, OpenAI Codex参与数学复核、校订、润色、编程和分册整理. 项目不主张所有AI输出当然享有独占权利. 增补可能仍有疏漏. 请结合指定版本的教材核对题号、约定和证明条件.

## 教材与第三方材料

- Allen Hatcher, [*Algebraic Topology*](https://pi.math.cornell.edu/~hatcher/AT/ATpage.html), Cambridge University Press, 2002. [英文版版权声明](https://pi.math.cornell.edu/~hatcher/AT/ATcopyright.html)说明了非商业个人使用时制作单份纸质或电子副本的条件.
- [Mitaka中文译本](https://mathtranslations.org/translations/74/), v7, 2026-12-16. 中文译本的获取与使用请遵守其发布方和相关权利人的要求.

项目不附两部教材的PDF、整页图像、全文文本或习题题面库. 为方便回查, 补编保留必要的定位编号、数学术语和公式. 公开分册按主题组织. 原书章节书签和对应页眉在本地合并时生成. 原著、译本、引用的第三方内容和嵌入字体等材料仍受各自适用的权利和许可约束. 本项目与原作者、译者及出版社无隶属关系, 增补内容的观点和错误不应归于他们.

本地生成的对照本包含用户提供的教材. 增补材料在其中仍按上述范围授权. 两份项目许可证均不授予公开分发完整对照本的权利. 请根据教材权利人的许可和适用法律使用原书与合并结果.

## 回查位置与表述差异

下表列出对照本从自备译本读取用语的4处位置, 以及保留数学记号和公式的条目. 分册页和译本页均为PDF物理页. 译本页指用语或相关数学内容的出处. 教材和译文中受保护的表达不在本项目的许可范围内.

| 条目与题号 | 分册页 | 译本页 | 说明 |
| --- | --- | ---: | --- |
| A092, §1.3第21题 | [习题解答第22页](supplements/solutions.pdf#page=22) | 75 | 证明中引用第23题的结论. 合并时从译本读取有限群作用的用语. |
| A094, §1.3第23题 | [习题解答第23页](supplements/solutions.pdf#page=23) | 75 | 独立分册以覆叠条件收尾. 合并时读取译本中的对应措辞. |
| A143, §2.1第16题(b) | [习题解答第40页](supplements/solutions.pdf#page=40) | 122 | 合并时读取关于道路连通分支的单射条件. |
| A311, §3.C第9题 | [习题解答第90页](supplements/solutions.pdf#page=90) | 274 | 合并时读取关于生成元次数与代数结构的用语. |
| A332和A333, §3.F第7、8题 | [习题解答第79至80页](supplements/solutions.pdf#page=79) | 318 | 保留解题所需的Hom与Ext正合序列. |
| P029, 命题3D.1 | [证明思路第9页](supplements/proofs.pdf#page=9) | 286 | 保留说明映射所需的记号和同胚关系. |

下列解答中的简短表述涉及原题的假设或结论, 可对照指定译本核对. 合并时沿用分册中的这些表述.

| 条目与题号 | 分册页 | 译本页 | 相关内容 |
| --- | --- | ---: | --- |
| A104, §1.3第33题 | [习题解答第24页](supplements/solutions.pdf#page=24) | 76 | 二部图中一对异侧顶点之间的边数. |
| A143, §2.1第16题(a) | [习题解答第40页](supplements/solutions.pdf#page=40) | 122 | 子空间与各道路连通分支的相交条件. |
| A154, §2.1第27题(b) | [习题解答第42页](supplements/solutions.pdf#page=42) | 123 | 将空间偶的同伦限制到边界球面上. |

## 文档字体

这里只提供排版后的PDF, 不附可安装字体文件. 文档的开放许可不授予单独提取、修改和再分发字体的权利.

| 字体 | 用途与许可信息 |
| --- | --- |
| Fandol宋、黑、楷 | 导航图层及三份分册. [CTAN归档说明](https://ctan.org/tex-archive/obsolete/fonts/fandol)列明GPL第3版及字体例外. |
| Latin Modern、Latin Modern Math | 拉丁文字和数学符号. 参见[GUST字体许可](https://ctan.org/pkg/lm)和[数学字体说明](https://ctan.org/pkg/lm-math). |
| Noto Sans SC | 导读、页眉和分册说明. 参见[SIL Open Font License 1.1](https://github.com/notofonts/noto-cjk/blob/main/Sans/LICENSE)及[文档嵌入说明](https://openfontlicense.org/ofl-faq/). |
| Segoe UI、Georgia | 导航和题解页眉等处保留文档内嵌子集. 遵循[微软文档嵌入说明](https://learn.microsoft.com/en-us/typography/fonts/font-faq), 不作为应用字体分发. |
