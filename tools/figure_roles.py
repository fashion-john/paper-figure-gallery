"""Read figure purpose from its caption and explicit gallery reviews."""

import json
import re


BACKGROUND = "研究背景"
METHOD = "方法框架"
WORKFLOW = "数据与评测流程"
RESULT = "实验结果"
GALLERY_CATEGORIES = (BACKGROUND, METHOD)


def gallery_reviews(root):
    """Use the previously inspected illustrated examples and explicit local corrections."""
    reviewed = {}
    catalog = root / "skills/paper-figure-craft/references/illustrated-index.json"
    if catalog.is_file():
        roles = {"background": BACKGROUND, "method": METHOD}
        for entry in json.loads(catalog.read_text(encoding="utf-8"))["examples"]:
            if entry["role"] in roles:
                reviewed[entry["key"]] = {"category": roles[entry["role"]]}
    layouts = root / "figure_layouts.json"
    if layouts.is_file():
        for key, layout in json.loads(layouts.read_text(encoding="utf-8")).items():
            reviewed[key] = {**reviewed.get(key, {}), **layout}
    return reviewed

FIGURE_NUMBER = re.compile(
    r"^\s*(?:figure|fig\.?)\s*(\d+)((?:\.\d+)+(?=\s*[:：]))?\s*(?=[:：.\s—–-]|$)", re.I
)
CAPTION_ROLES = (
    (RESULT, r"^(?:(?:the|our)\s+)?(?:statistical analysis|learning curves?|ablation (?:study|results?)|sensitivity analysis|accuracy comparison|performance comparison|quantitative (?:comparison|results?)|training (?:loss|curves?))\b"),
    (RESULT, r"^(?:(?:additional|detailed|main) )?(?:experimental|numerical|qualitative|simulation|evaluation) results?(?=$|[.:;,()]| (?:on|in|for|by|using|under|of|with|from|about|showing|compared|and)\b)"),
    (RESULT, r"^(?:(?:the|our|overall|average|empirical) )*(?:performance|accuracy|precision|recall|success rate|error rate|runtime|peak memory|training time|inference time|inference latency|throughput) (?:of|on|across|under|for|with|versus|vs\.?)\b"),
    (RESULT, r"^(?:(?:a|an|the) )?(?:radar|bar|scatter|line|box|violin) (?:chart|plot|graph)s? of (?:the )?(?:(?:different|model|models|task|models'|methods'|training|validation|test) )*(?:performance|accuracy|precision|recall|runtime|latency|scores|results|error|correlation)\b"),
    (BACKGROUND, r"^(?:a |an |the )?(?:motivating (?:example|case|scenario|illustration)|motivation (?:for|behind)|illustration of (?:the |a )?(?:problem setting|failure case))\b"),
    (WORKFLOW, r"^(?:an? |the )?(?:(?:illustration|overview|schematic) of )?(?:(?:the|our|proposed|overall) )*(?:data|dataset|benchmark|corpus) (?:construction|collection|curation|generation|annotation|creation|preparation)(?: (?:pipeline|workflow|procedure|protocol|process|flow|methodology))?(?=$|[.:;,]| (?:for|to|of|in|overview)\b)"),
    (WORKFLOW, r"^(?:an? |the )?(?:(?:illustration|overview|schematic) of )?(?:(?:the|our|proposed|[\w-]+-as-a-judge) )*(?:evaluation|annotation|benchmarking|scoring) (?:pipeline|workflow|protocol|framework)\b"),
    (METHOD, r"^(?:an? |the )?(?:(?:an? )?(?:illustration|overview|schematic) of )?(?:(?:the|our|proposed|overall|general|high-level|model|system|training|inference|end-to-end) ){0,5}(?:architecture|framework|workflow|pipeline)\b|^multi[- ]perspective reasoning of\b"),
)
CAPTION_ROLES = tuple((role, re.compile(pattern, re.I)) for role, pattern in CAPTION_ROLES)


def caption_text(caption):
    return " ".join(FIGURE_NUMBER.sub("", caption).strip(": .—–-").split())


def caption_role(caption):
    body = caption_text(caption)
    return next((role for role, pattern in CAPTION_ROLES if pattern.search(body)), "")


RESULT_HEADING = re.compile(
    r"\b(?:results?|ablation|sensitivity|error (?:case )?analysis|type [ivx]+ error rate|learning curves?|scaling laws?|"
    r"distributions? of|statistical (?:analysis|comparison)|measured effects?|performance (?:overview|comparisons?|and calibration)|"
    r"(?:person|system|model|task|overall|benchmark|test|validation|human|comparative) performance|"
    r"(?:performance|accuracy|efficiency|runtime|latency|throughput|loss|perplexity|error rate) "
    r"(?:of|on|vs\.?|under|across|over|by|comparison|evaluation|trade-?off|as a function)|"
    r"(?:impact|effect|influence) of .{1,105} on (?:.{1,35} )?(?:performance|accuracy|error|latency|loss|perplexity)|"
    r"(?:quantitative|qualitative|empirical|experimental|visual) comparisons?|example evaluation|"
    r"(?:mean|median|weighted|average) (?:Δ?metric\w*|[\w-]+ scores?|accuracy|error rates?)|"
    r"(?:top[- ]?[1-9][0-9]? )?accuracy (?:drop|gain|improvement)|as a function of|"
    r"(?:rate|ratio|percentage) of (?:fail(?:ure|ed)|successful|correct|incorrect)\w*|"
    r"(?:count|proportion|number|fraction|percentage) of .{1,100} (?:across|vs\.?|as a function)|"
    r"training (?:dynamics|curves?|loss)|convergence (?:curves?|comparison))\b",
    re.I,
)
PLOT_EVIDENCE = re.compile(
    r"\b(?:x\s*[-–− ]\s*axis|y\s*[-–− ]\s*axis|vertical axis|horizontal axis|"
    r"error bars?|(?:standard|sampling) error|confidence intervals?|boxplots?|heatmaps?|histograms?|"
    r"(?:scatter|bar|line|box|violin|radar|density|ridge|ROC|precision.recall) (?:plots?|charts?|curves?)|"
    r"(?:plots?|curves?|bars?) (?:of|represent|indicate|show)|subplots?|confusion matri(?:x|ces)|"
    r"(?:left|right|top|bottom) plot|loss (?:curves?|landscapes?)|compilation success rate|"
    r"(?:t[\s-]?SNE|UMAP) (?:plot|visuali[sz]ation|projection)|(?:average|mean|median) (?:accuracy|score|performance|runtime|perplexity)|"
    r"across (?:all |different )?(?:datasets|methods|benchmarks|models) (?:and|for|under)|"
    r"(?:higher|lower) (?:values? |scores? )?(?:are|is) better|outperform\w* the (?:other |previous )?baselines?|"
    r"(?:circle|tick|dot|bar|triangle)s? (?:denote|represent) (?:the )?(?:means?|observations?|medians?|averages?))\b",
    re.I,
)
NON_DIAGRAM = re.compile(
    r"\b(?:pseudocode|source code|prompt (?:template|specification)|"
    r"(?:pipeline|workflow) (?:configuration|code|specification))\b"
    r"|^(?:the |our |an? )?(?:example |sample |system |user )?prompts? (?:used|given|provided|for)\b"
    r"|^(?:the |an? )?(?:(?:randomly sampled|representative) (?:samples?|examples?)|"
    r"(?:examples?|samples?|gallery) of (?:[\w-]+ ){0,4}(?:prompts|outputs|samples|generations|data instances)|"
    r"visual (?:results|differences) across)\b"
    r"|\bfailure cases?\s*[:.]\s*(?:generated (?:samples|images)|qualitative comparison)\b"
    r"|\b(?:dataset|sample) galleries\b",
    re.I,
)
BACKGROUND_HEADING = re.compile(
    r"\b(?:research motivation|motivating (?:example|case|figure|illustration|scenario)|"
    r"motivation (?:for|behind|of)|(?:schematic |conceptual )?problem (?:setting|illustration|formulation)|"
    r"(?:conceptual|explanatory) (?:overview|diagram|illustration)|"
    r"(?:example|illustration) of (?:the |an? |our )?(?:task|problem|failure|challenge|typical scenario)|"
    r"illustrati(?:on|ve) (?:examples?|scenario|comparison) of)\b",
    re.I,
)
DIAGRAM_HEADING = re.compile(
    r"\b(?:architectures?|frameworks?|flow[ -]?charts?|workflows?|pipelines?|"
    r"(?:training|inference|task-solving|evaluation|annotation|retrieval|generation|design) "
    r"(?:procedure|process|strategy|paradigm)|(?:annotation|data collection|evaluation) protocol|"
    r"(?:system|method|model|architecture|pipeline|training|inference) overview|"
    r"(?:overview|schematic|illustration) of (?:our(?: proposed)?|the proposed)\b|"
    r"(?:block|system|architecture|process|data flow|timing|network) diagrams?|"
    r"(?:schematic|diagram|structure) of .{1,65}\b(?:layers?|blocks?|encoders?|decoders?|modules?|mechanism)|"
    r"multi[- ](?:perspective reasoning|agent interaction) of)\b",
    re.I,
)
PROCEDURE = re.compile(
    r"\b(?:the (?:first|second|third|final) (?:step|stage|phase)|(?:step|stage|phase) [1-9]|"
    r"(?:first|then|subsequently|finally) (?:we|the|it)|prior to (?:training|inference)|"
    r"(?:consists? of|comprises?|composed of) .{0,36}\b(?:stages?|phases?|steps?|modules?|components?)|"
    r"(?:arrows?|lines?) (?:indicate|represent|connect|show|denote)|"
    r"(?:the|each) (?:input|output) (?:is|are) (?:fed|passed|processed|transformed|provided)|"
    r"(?:used|fed|passes) as (?:the |an? )?input|(?:forward|backward) pass)\b",
    re.I,
)
CONCRETE_CASE = re.compile(r"\b(?:illustrat\w*|examples?|scenarios?|cases?|toy|same (?:input|scene|question))\b", re.I)
PROBLEM = re.compile(
    r"\b(?:fails? to|cannot|unable to|failure|mis(?:classif\w*|interpret\w*|lead\w*)|"
    r"erroneous|incorrect|mistake|ambigu\w*|limitation|drawback|bottleneck|"
    r"challenge|problem|gap|why|misunderstand\w*|lack of)\b", re.I,
)
OVERVIEW = re.compile(r"\b(?:overview|illustration|diagram|schematic)\b", re.I)
BARE_QUALITATIVE = re.compile(
    r"^(?:(?:a|the|representative|additional|more|typical|qualitative) )*(?:failure|success) cases? "
    r"of (?:our|the proposed) [^.!?]{1,70}[.!]?$", re.I
)


def caption_describes_process(caption):
    body = caption_text(caption)
    return bool(DIAGRAM_HEADING.search(body[:180]) and PROCEDURE.search(body))


def gallery_category(caption, original_category, review):
    """Admit a schematic on positive evidence. Figure position and auto labels alone are insufficient."""
    if review.get("exclude_from_gallery"):
        return None
    reviewed_category = review.get("category") or original_category
    if review.get("pattern") or review.get("category"):
        return METHOD if reviewed_category == WORKFLOW else (
            reviewed_category if reviewed_category in GALLERY_CATEGORIES else None
        )

    # Text extracted from two-column PDFs can split a single word with a line-end hyphen.
    body = re.sub(r"(?<=\w)[\u00ad‐-]\s+(?=[a-z]{2,}\b)", "", caption_text(caption))
    opening = re.sub(r"^(?:\([a-z]\)|(?:left|top):)\s*", "", body, flags=re.I)
    heading = re.split(r"(?<!\d)[.!?]\s+|;\s+", opening, maxsplit=1)[0][:240]
    role = caption_role(caption)
    if role == RESULT or RESULT_HEADING.search(heading) or NON_DIAGRAM.search(body[:400]) or BARE_QUALITATIVE.fullmatch(body):
        return None
    if PLOT_EVIDENCE.search(body):
        return None
    if role == BACKGROUND or BACKGROUND_HEADING.search(heading):
        return BACKGROUND
    if role in (METHOD, WORKFLOW) or DIAGRAM_HEADING.search(heading):
        return METHOD
    if PROCEDURE.search(body) and (OVERVIEW.search(heading) or len(PROCEDURE.findall(body)) >= 2):
        return METHOD
    if CONCRETE_CASE.search(heading) and PROBLEM.search(body):
        return BACKGROUND
    return None
