# 从文字资料原创科研图

这两项测试只提供文字输入。每项由 Paper Figure Craft 根据冻结的 Skill 自主选择构图并完成绘制。两项均为虚构研究情境，用于展示动机图和方法图的生成过程。

## 短提示词到研究动机图

一个港口通道的状态在两份通告之间发生变化。Skill 选择了共享问题和按时刻排列的通告时间线，并列画出各自被检索的通告与答案。

[![时间约束与关键词检索的原创研究动机图](originals/temporal-notices.png)](originals/temporal-notices.png)

[可编辑 SVG](originals/temporal-notices.svg) · [174 mm 通栏预览](originals/temporal-notices-174mm.png)

<details>
<summary>实际使用的提示词</summary>

```text
用 $paper-figure-craft 画一张英文论文研究动机图。一个虚构的港口巡检例子：值班员在 16:45 问 North access lane 是否可以通行。当天 15:10 的旧通告写着 OPEN，16:20 发布的新通告因积水将通道改为 CLOSED 并取代旧通告。在这个例子中，只按关键词检索的系统找到了旧通告，回答可以通行；考虑问题时间的检索选择当时有效的新通告，回答关闭。请用这一个场景把方法为何会给出不同答案画清楚。交付可编辑 SVG 和 PNG，并检查 174 mm 通栏预览。
```

</details>

## 方法资料到框架图

Skill 把方法稿画成双路输入、地图更新分支和一条候选回边，并在底部用“连续一致”和“状态交替”两组单元观察解释三帧判定规则。配准失败沿独立箭头进入复核队列。

[![巡检车双层地图的原创框架图](originals/inspection-map.png)](originals/inspection-map.png)

[可编辑 SVG](originals/inspection-map.svg) · [174 mm 通栏预览](originals/inspection-map-174mm.png) · [实际输入的方法稿](originals/inspection-map-method.md)

<details>
<summary>实际使用的提示词</summary>

```text
用 $paper-figure-craft，根据附上的《巡检车双层地图》方法资料，原创绘制一张英文论文框架图。希望读者看清输入怎样进入两层地图、复核走哪条路径，以及临时候选怎样在下一帧被重新判断。图内用一个小示意帮助读者理解这条规则。交付可编辑 SVG 和 PNG，并检查 174 mm 通栏预览。
```

</details>

## 结果核对

两幅图各独立画成一次，按 174 mm 通栏查看实际渲染。动机图的共同问题、三个时刻、证据选择和答案均可追踪。框架图的两路输入、复核出口、长期与候选写入条件和下一帧回路均可追踪。图中文字、节点、流程箭头和局部示意都使用原生 SVG 对象。[原创绘图流程](../skills/paper-figure-craft/references/original.md)
