export const language = new URL(location.href).searchParams.get('lang') === 'zh' ? 'zh' : 'en';
export const locale = language === 'zh' ? 'zh-CN' : 'en-US';
const strings = {
  "逐栋浏览602栋高层建筑的模型图片、基本信息、材料用量、模态、输入反应谱与精细模型地震响应。": "Explore 602 tall buildings: structural images, building properties, material quantities, modes, input spectra and refined-model seismic responses.",
  "高层建筑地震数据库 · Building Explorer": "Building Explorer | Regional Seismic Loss Database",
  "高层建筑地震数据库": "Regional Seismic Loss Database",
  "GitHub 数据与代码": "Data & code on GitHub",
  "建筑目录": "Building catalog",
  "建筑目录 602": "Building catalog 602",
  "住宅 346 栋 · 办公楼 256 栋": "346 residential · 256 office buildings",
  "搜索建筑编号": "Search building ID",
  "如 TB0275": "e.g. TB0275",
  "建筑功能": "Occupancy",
  "全部建筑": "All buildings",
  "住宅": "Residential",
  "办公楼": "Office",
  "正在读取目录": "Loading catalog…",
  "高度 / 层数": "Height / storeys",
  "选择建筑": "Select a building",
  "栋建筑": "buildings",
  "个楼层": "storeys",
  "公开数据以建筑与楼层为单位。": "Building- and storey-level public data.",
  "正在读取建筑数据…": "Loading building data…",
  "BUILDING EXPLORER / 建筑档案": "BUILDING EXPLORER / MODEL PROFILE",
  "下载本栋数据": "Download building data",
  "数据页面": "Data pages",
  "概览": "Overview",
  "材料用量": "Materials",
  "输入反应谱": "Input spectrum",
  "楼层响应": "Responses",
  "模态数据": "Modes",
  "建筑模型": "Structural model",
  "轴测视图": "Axonometric view",
  "梁": "Beams",
  "柱": "Columns",
  "墙": "Walls",
  "连梁": "Coupling beams",
  "斜撑": "Braces",
  "静态结构示意图，各栋独立缩放。": "Static structural illustration; each building is scaled independently.",
  "层间位移角沿高分布": "Interstorey drift profile",
  "X 方向": "X direction",
  "Y 方向": "Y direction",
  "原模型 X/Y 方向 · 位移角以百分数显示 · 保留全部分析楼层": "Original X/Y axes · Drift shown in percent · All analysis storeys included",
  "整栋材料参考用量": "Building material inventory",
  "查看逐层数据": "View storey data",
  "整栋材料用量": "Building material quantities",
  "下载材料 CSV": "Download materials CSV",
  "材料模型分组用于定义 YR、YS；型钢质量占比由当前钢筋与型钢用量计算，两项分别提供。材料参考用量的统计范围为地上分析楼层。": "The material model class defines YR and YS. The structural-steel mass fraction is calculated from the reinforcement and structural-steel quantities and is reported separately. Material reference quantities cover the above-ground analysis storeys.",
  "逐层材料用量": "Storey material quantities",
  "下载谱数据": "Download spectrum CSV",
  "横轴为查谱周期，纵轴为谱加速度。模态查谱周期及周期折减系数见“模态数据”。该曲线对应本栋 RS1 工况。": "The horizontal axis is the spectrum lookup period; the vertical axis is spectral acceleration. Modal lookup periods and period reduction factors are listed under Modes. This curve represents the building’s RS1 analysis case.",
  "精细模型楼层响应": "Refined-model storey responses",
  "下载响应 CSV": "Download responses CSV",
  "响应量": "Response quantity",
  "层间位移角 IDR（%）": "Interstorey drift ratio, IDR (%)",
  "等效惯性加速度（m/s²）": "Equivalent inertia acceleration (m/s²)",
  "显示方向": "Direction",
  "X 与 Y": "X and Y",
  "仅 X": "X only",
  "仅 Y": "Y only",
  "加速度定义为楼层惯性力 / 楼层质量，区别于绝对峰值楼层加速度。缺失值显示为空，并在曲线上断开。水平位移和楼层剪力尚未发布。": "Acceleration is defined as storey inertia force divided by storey mass; it differs from absolute peak floor acceleration. Missing values are blank and break the plotted curves. Horizontal displacement and storey shear are not yet published.",
  "楼层响应数值": "Storey response values",
  "RS1 · 原模型 X/Y": "RS1 · Original X/Y axes",
  "模态周期与质量参与系数": "Modal periods and mass participation",
  "质量参与系数在页面中以百分数显示，CSV 使用 0–1 比例。方向角相对于原模型 X 轴。": "Mass participation is shown as a percentage; CSV values use fractions from 0 to 1. Direction angles are measured from the original model X axis.",
  "周期折减系数的定义": "Period reduction factor definitions",
  "参考周期折减系数 = 参考查谱周期 / 同一模态的未折减动力周期。": "Reference period reduction factor = reference spectrum lookup period / unreduced dynamic period of the same mode.",
  "响应计算周期折减系数 = 响应工况查谱周期 / 同一模态的未折减动力周期。取值为 1 时，查谱周期等于未折减动力周期。": "Response period reduction factor = response-case spectrum lookup period / unreduced dynamic period of the same mode. A value of 1 means that the lookup period equals the unreduced dynamic period.",
  "字段定义与数据许可": "Field definitions (Chinese) & license",
  "低型钢组": "Low-steel group",
  "中型钢组": "Intermediate-steel group",
  "高型钢组": "High-steel group",
  "一阶主平动 T1": "First principal translation T1",
  "一阶主平动 T2": "First principal translation T2",
  "T1 方向二阶平动": "Second translation in T1 direction",
  "T2 方向二阶平动": "Second translation in T2 direction",
  "一阶扭转": "First torsion",
  "混凝土体积": "Concrete volume",
  "钢筋质量": "Reinforcement mass",
  "型钢质量": "Structural-steel mass",
  "没有符合条件的建筑。": "No buildings match your filters.",
  "选择": "Select",
  "层": "storeys",
  "楼层": "Storey",
  "标高": "Elevation",
  "层间位移角（%）": "Interstorey drift ratio (%)",
  "相对分析基底标高（m）": "Elevation above analysis base (m)",
  "分析高度": "Analysis height",
  "地上分析层数": "Above-ground analysis storeys",
  "一阶主平动周期 T1": "First principal translation period T1",
  "一阶主平动周期 T2": "First principal translation period T2",
  "基本风压": "Basic wind pressure",
  "分析模型总面积": "Total analysis floor area",
  "上部结构分析质量": "Superstructure analysis mass",
  "平均分析层高": "Mean analysis storey height",
  "YC · 单位面积混凝土量": "YC · Concrete volume per floor area",
  "YR · 钢筋相关用量指标": "YR · Reinforcement-related quantity index",
  "YS · 独立型钢用量指标": "YS · Separate structural-steel quantity index",
  "材料统计楼面面积": "Material inventory floor area",
  "论文材料模型分组": "Material model class",
  "当前型钢质量占比": "Structural-steel mass fraction",
  "当前用量含钢类别": "Steel composition class",
  "逐层数据范围": "Storey coverage",
  "分析层号": "Analysis storey",
  "混凝土（m³）": "Concrete (m³)",
  "钢筋（kg）": "Reinforcement (kg)",
  "型钢（kg）": "Structural steel (kg)",
  "分析工况": "Analysis case",
  "谱平台系数 αmax": "Spectrum plateau coefficient αmax",
  "特征周期 Tg": "Characteristic period Tg",
  "阻尼比": "Damping ratio",
  "查谱周期（s）": "Spectrum lookup period (s)",
  "谱加速度 Sa（m/s²）": "Spectral acceleration Sa (m/s²)",
  "标高（m）": "Elevation (m)",
  "模态角色": "Mode role",
  "模态序号": "Mode number",
  "动力周期（s）": "Dynamic period (s)",
  "X 质量参与（%）": "X mass participation (%)",
  "Y 质量参与（%）": "Y mass participation (%)",
  "方向角（°）": "Direction angle (°)",
  "参考周期折减系数": "Reference period reduction factor",
  "参考查谱周期（s）": "Reference lookup period (s)",
  "响应计算周期折减系数": "Response period reduction factor",
  "工况查谱周期（s）": "Response-case lookup period (s)",
  "建筑数据未能读取": "Building data could not be loaded",
  "目录未能读取": "The catalog could not be loaded",
  "设防烈度": "Design intensity",
  "匿名结构轴测图": "Anonymous structural axonometric view",
  "无法读取数据": "Unable to load data",
  "请刷新页面重试。": "Please refresh the page and try again.",
  "目录读取失败": "Unable to load the catalog",
  "请通过网站地址或本地网页服务打开。": "Please open the website using its URL or a local web server.",
  "剪力墙结构": "Shear-wall structure",
  "框筒结构": "Frame–core structure",
  "框支剪力墙结构": "Frame-supported shear-wall structure",
  "框剪结构": "Frame–shear-wall structure"
};
export const t = message => language === 'en' ? (strings[message] ?? message) : message;

export function localizeDocument() {
  document.documentElement.lang = language === 'zh' ? 'zh-CN' : 'en';
  if (language === 'zh') {
    const reverse = new Map(Object.entries(strings).map(([zh, en]) => [en, zh]));
    const walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      if (['SCRIPT', 'STYLE'].includes(node.parentElement?.tagName)) continue;
      const key = node.textContent.trim();
      if (reverse.has(key)) node.textContent = node.textContent.replace(key, reverse.get(key));
    }
    for (const el of document.querySelectorAll('[placeholder], [aria-label], meta[name="description"]')) {
      for (const attr of ['placeholder', 'aria-label', 'content']) {
        const value = el.getAttribute(attr);
        if (reverse.has(value)) el.setAttribute(attr, reverse.get(value));
      }
    }
  }
  const button = document.getElementById('language-toggle');
  button.textContent = language === 'en' ? '中文' : 'English';
  button.setAttribute('aria-label', language === 'en' ? 'Switch to Chinese' : 'Switch to English');
  button.addEventListener('click', () => {
    const url = new URL(location.href);
    if (language === 'en') url.searchParams.set('lang', 'zh');
    else url.searchParams.delete('lang');
    location.assign(url.href);
  });
}
