# 从文字资料原创科研图

两项案例都从文字开始，分别使用一段提示词和一份方法资料。下面是用同一组输入重做的版本，两项均为虚构研究情境。[上一版的同题案例](https://github.com/fashion-john/paper-figure-gallery/blob/61c85ca72351b00b31cfd15a0cf593f891f3295f/docs/text-to-figure.md)

## 短提示词到研究动机图

积水插图交代关闭原因，两份通告和查询时刻放在同一条生效时间轴。下方用共同列比较两种检索各自选中的证据、它在 16:45 的效力，以及得出的答案。

[![时间约束与关键词检索的原创研究动机图](originals/temporal-notices.png)](originals/temporal-notices.png)

[可编辑 SVG](originals/temporal-notices.svg) · [174 mm 通栏预览](originals/temporal-notices-174mm.png)

<details>
<summary>实际使用的提示词</summary>

```text
用 $paper-figure-craft 画一张英文论文研究动机图。一个虚构的港口巡检例子：值班员在 16:45 问 North access lane 是否可以通行。当天 15:10 的旧通告写着 OPEN，16:20 发布的新通告因积水将通道改为 CLOSED 并取代旧通告。在这个例子中，只按关键词检索的系统找到了旧通告，回答可以通行；考虑问题时间的检索选择当时有效的新通告，回答关闭。请用这一个场景把方法为何会给出不同答案画清楚。交付可编辑 SVG 和 PNG，并检查 174 mm 通栏预览。
```

</details>

## 方法资料到框架图

从 RGB 场景和深度示意开始，用同一个高亮网格位置串起投影后的观测、三次状态比较，以及长期层和候选层。把配准失败的出口放在步骤旁边，把候选证据复用的回边放在图下方。

[![巡检车双层地图的原创框架图](originals/inspection-map.png)](originals/inspection-map.png)

[可编辑 SVG](originals/inspection-map.svg) · [174 mm 通栏预览](originals/inspection-map-174mm.png) · [实际输入的方法稿](originals/inspection-map-method.md)

<details>
<summary>实际使用的提示词</summary>

```text
用 $paper-figure-craft，根据附上的《巡检车双层地图》方法资料，原创绘制一张英文论文框架图。希望读者看清输入怎样进入两层地图、复核走哪条路径，以及临时候选怎样在下一帧被重新判断。图内用一个小示意帮助读者理解这条规则。交付可编辑 SVG 和 PNG，并检查 174 mm 通栏预览。
```

</details>

## 结果核对

两幅图都核对了 174 mm 通栏的彩色和灰度渲染。文字、时间轴、深度示意、网格和连线均为原生 SVG 对象。每幅 SVG 嵌入一张可独立替换的合成场景，用于表现虚构的观测环境。[原创绘图流程](../skills/paper-figure-craft/references/original.md)

<details>
<summary>合成场景使用的 ImageGen 提示词</summary>

场景使用 Codex 内置 ImageGen 从文字生成。图中的框选、文字、时间轴和方法连线在 SVG 中绘制。

**港口通道**

```text
Use case: scientific-educational. Generate a single, horizontal, realistic documentary photograph to be used as a small evidence inset in a high-end scientific paper figure about a fictional marine terminal access lane closed due to standing water. A sharply framed elevated three-quarter eye-level view, looking along a single wet asphalt access lane beside a working harbor after a rainstorm. In the lower middle-right of the frame, make standing water unmistakable: wide shallow pools sit across the lane markings and reflect an overcast sky. On the left beyond a concrete quay are cool slate water and simple moored port infrastructure; on the far right is a modest fence and distant blue-gray warehouses. Leave a clean line of sight into the site. Restrained steel blue and natural asphalt gray, with subtle ochre road markings, editorial photograph color grading and real physical textures. Simple visual hierarchy that reads in a 3 cm thumbnail; horizon at upper quarter. No people, no readable signs, no letters, no diagrams, no graphical overlays, no border, no logos, no time/date or watermark. The main pool of water and lane markings must be clear at small size. Landscape approximately 3:2.
```

**巡检车间**

```text
Use case: scientific-educational. Produce one realistic, landscape RGB camera frame for a robotics paper figure about a fictional indoor inspection robot. Camera is about 0.65 meters above the floor in a tidy industrial workshop aisle. The main object is a single low, burnt-orange rigid toolbox/case, set on the concrete floor about two meters ahead, just right of the centerline. A sober gray metal shelving bank on the left, a plain muted cyan-blue cabinet on the right and a neutral back wall establish spatial depth. Straight forward camera perspective, floor and orange case distinct even as a small image. The case should occupy around 20 percent of the width and be entirely visible in the lower central third, with its contact with the floor obvious. Diffuse overhead light, clean editorial scientific example capture, restrained slate-blue, gray and amber. No robot in the foreground, no people, no extra cases on the floor, no graphic overlay, no text, no logo, no border, no watermark. Landscape approximately 3:2.
```

</details>
