from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as V,WD_TABLE_ALIGNMENT as T
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt,Inches,RGBColor
from pathlib import Path
from docx.text.run import Run
import sys
dest=Path(sys.argv[1])
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
sec.footer_distance=Inches(.49);sec.header_distance=Inches(.44)
def elem(tag,**kw):
    o=E("w:"+tag)
    for k,v in kw.items():o.set(qn("w:"+k),str(v))
    return o
def setf(o,size=12,bold=False,east="Songti SC",color='151D1B'):
    o.font.name="Times New Roman"
    o.font.size=Pt(size);o.font.bold=bold
    o.font.color.rgb=RGBColor.from_string(color)
    t=o._element.get_or_add_rPr().rFonts
    for attr in list(t.attrib.keys()):
        if 'theme' in attr.lower(): del t.attrib[attr]
    t.set(qn('w:eastAsia'),east)
def sty(n,s,b=False,after=6,before=0,c='151D1B'):
    st=doc.styles[n];setf(st,s,b,color=c)
    fmt=st.paragraph_format
    fmt.line_spacing=Pt({'Normal':17,'Title':25,'Heading 1':23,'Note':14.5,'Header':15,'Footer':15}.get(n,16));fmt.space_after=Pt(after);fmt.space_before=Pt(before)
    for border in st.element.xpath("./w:pPr/w:pBdr"): border.getparent().remove(border)
    return st
sty('Normal',12)
sty('Title',18,True,9,0,'000000')
sty('Heading 1',15,True,6,12,'000000')
sty('Heading 2',13,True,5,9,'000000')
sty('Footer',10,False,0,0,'576960')
sty('Header',10,False,0,0,'576960')
for nm,sz,co in [('Note',10.5,'495A54'),('Table copy',11,'151D1B')]:
    doc.styles.add_style(nm,1);doc.styles[nm].base_style=doc.styles['Normal']
    sty(nm,sz,False,0 if nm=='Table copy' else 5,0,co)
hp=sec.header.paragraphs[0]
hp.alignment=A.RIGHT
hp.add_run('移动花盆研发方案　　2026 年 12 月 16 日')
fp=sec.footer.paragraphs[0]
fp.alignment=A.CENTER
fp._p.append(elem('fldSimple',instr='PAGE'))
def link(p,txt,url):
    h=elem('hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=p.add_run(txt);r.font.color.rgb=RGBColor.from_string('12586B');r.underline=True
    h.append(r._r);p._p.append(h)
def fill(p,text):
    for item in ([text] if isinstance(text,str) else text):
        if isinstance(item,tuple):link(p,*item)
        elif item.startswith('*'):p.add_run(item[1:]).bold=True
        else:p.add_run(item)
    return p
def para(text,note=False,top=0):
    p=doc.add_paragraph(style='Note' if note else 'Normal')
    if top:p.paragraph_format.space_before=Pt(top)
    return fill(p,text)
def head(txt):return doc.add_paragraph(txt,'Heading 1')
def new(txt,first=False):
    p=doc.add_paragraph(txt,'Title' if first else 'Heading 1')
    if not first:
        p.paragraph_format.page_break_before=True
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(9)
        for r in p.runs:setf(r,17,True,color='000000')
    return p
def table(rows,widths,align=(),pad=77,grid=False):
    tb=doc.add_table(rows=0,cols=len(widths));tb.alignment=T.CENTER;tb.autofit=False
    props=tb._tbl.tblPr
    props.append(elem('tblCellMar'))
    for side,val in [('left',95),('right',95),('top',pad),('bottom',pad)]:
        props[-1].append(elem(side,w=val,type='dxa'))
    b=elem('tblBorders')
    for side in ['top','left','right','bottom','insideH','insideV']:b.append(elem(side,val='single',sz=5,color='CED7D4' if grid else 'D9D9D9'))
    props.append(b)
    for col,w in zip(tb.columns,widths): col.width=Inches(w)
    for i,row in enumerate(rows):
        rr=tb.add_row();pr=rr._tr.get_or_add_trPr();pr.append(elem('cantSplit'))
        if i==0 and not grid:pr.append(elem('tblHeader'))
        for j,(c,txt,w) in enumerate(zip(rr.cells,row,widths)):
            c.width=Inches(w);c.vertical_alignment=V.CENTER
            bg=('DFEBE9' if (i,j) in [(0,0),(0,2),(0,4)] else 'F6F8F6') if grid else ('DFE7EA' if i==0 else ('F6F8F8' if i%2==0 else 'FFFFFF'))
            c._tc.get_or_add_tcPr().append(elem('shd',fill=bg))
            p=c.paragraphs[0];p.style='Table copy';p.paragraph_format.line_spacing=Pt(16 if grid else 15)
            if grid:p.alignment=A.CENTER
            elif j in align:p.alignment=A.RIGHT
            else:p.alignment=A.LEFT
            fill(p,txt)
            if grid or i==0:
                for run in p.runs:
                    setf(run,12 if grid else 11,True,color='183B3C')
            if i==0 and not grid:p.paragraph_format.keep_with_next=True
    return tb
UMN="https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/lighting-for-indoor-plants"
VISHAY="https://www.vishay.com/docs/84323/designingveml7700.pdf"
QTR="https://www.pololu.com/product/4248"
SUN="https://www.pololu.com/docs/0J19/3"
DRIVER="https://www.cytron.io/cytron/p-3amp-4v-16v-dc-motor-driver-2-channels"

new('能自己选位置的花盆',True)
para(['*建议用双轮底盘托着一盆花，沿一条经过 18 格的黑线移动。','出门前选好植物，车上的照度计在叶片高度测光。白天太暗就找亮处，太亮就找阴处，合适就不动。主控在本地运行，断网不影响判断。'])
head('一条环线覆盖 3 行 6 列')
para('暂按每格边长 30 cm，在 90 × 180 cm 的平整地垫上设置 18 个停车位。每格中心放一个黑色标记。按箭头连接格心，车可以正走或转身反向走。不要把所有格子边框都贴成黑线。')
table([
['A1  →','A2  →','A3  →','A4  →','A5  →','A6  ↓'],
['B1  ↑','B2  ↓','B3  ←','B4  ↓','B5  ←','B6  ↓'],
['C1  ↑','C2  ←','C3  ↑','C4  ←','C5  ↑','C6  ←']
],[6.5/6]*6,pad=118,grid=True)
para('箭头表示正向的下一站。A1 是起点，可加遮阴棚。底色标出下方演示涉及的三个停车位。',True,5)
head('同一盏灯下，换一种花会发生什么')
para('先做一次巡测，再让车停在 A3。保持灯光不变，示例中 A1 至 A5 的照度依次为 1,400、2,800、5,000、8,500 和 13,000 lx。每次都从 A3 开始。')
table([['植物档案','演示区间（lx）','花盆的动作'],
['白掌（耐阴）','800–2,200','A3 太亮，经过 A2，停在遮阴的 A1。'],
['秋海棠（中光）','3,000–8,000','A3 已合适，保持不动。'],
['天竺葵（喜光）','11,000–20,000','A3 太暗，经过 A4，停在明亮的 A5。']],[1.4,1.42,3.68],align=(1,),pad=82)
para(['分组参考',('明尼苏达大学园艺指南',UMN),'。表中上下限用于演示控制逻辑，需按品种、生长阶段和现场光源另行标定。照度计不能直接测出植物一天获得的光合有效光量。'],True,6)
head('三周内的交付范围')
para('目标是在有围挡的室内地面，自主完成认格、选位、停车复测和异常停机。首版用一盆小花验证。无人照看前还要实测续航、防漏、强光干扰和故障恢复。')
new('硬件选型与安装')
para(['*先量湿重和最大外径。','建议用盆口直径 10–12 cm、浇透并沥水后连盆带托盘不超过 1.5 kg 的小盆起步。以下是设计假设，选电机前要把底盘、电池和外壳也计入总重。'])
head('首版用料与预算')
table([['部件','建议规格与数量','预留（元）'],
['主控与操作','ESP32-S3 开发板、实时时钟 DS3231、OLED 屏各 1 块，选档和确认键各 1 个。','55–100'],
['光照与循迹',[('VEML7700',VISHAY),' 照度计 1 个，灰度板 1 块。参考 ',('QTR-MD-08A',QTR),' 的 8 mm 间距。'],'60–150'],
['底盘与驱动',['6 V 带编码器的 25 mm 减速电机 2 个，直径 60 mm 胶轮 2 个，万向支撑和底板 1 套，双路驱动 1 块，参考 ',('MDD3A',DRIVER),'。'],'130–230'],
['供电与保护','带保护的 2 串成品电池及配套充电器 1 套，稳压模块、保险、总开关、急停、碰撞开关和电量检测各 1 套。','90–160'],
['托盘与场地','防漏托盘、限位圈、防滑垫各 1 件，哑光白垫、黑胶带、遮阴板、围挡和连接线各 1 套。','65–160'],
['合计','按同类模块估算，未计花盆、灯具、工具和人工。','400–800']],[1.27,4.2,1.03],align=(2,),pad=76)
para('以上金额用于立项预留，未核对供应商报价和到货周期。先确认电机、驱动和电源三者匹配。',True,5)
para('轮径 60 mm 时，6 cm/s 约需 19 转/分。先试空载 30–60 转/分的减速电机，确认满载能平稳起步。按厂家堵转电流核对驱动、电池和稳压模块的峰值能力。')
head('从下往上装')
para(['*底部。','驱动轮放在盆的两侧，让轮轴中点对准盆心。电池固定在低处，托盘带止滑和限位。车体带防撞条的回转直径先控制在 24 cm 内，每边余量约 3 cm。另查叶片、探杆和遮阴棚的净空。'])
para(['*中层。','电机支路用升降压模块稳到 6 V，主控按开发板输入规格独立稳压，共地。驱动和电源要能承受启动电流，并有堵转保护。编码器输出匹配 3.3 V 逻辑。急停切断电机供电。'])
para(['*上部。','照度计固定在盆边短杆上，略高于叶顶，水平朝上。旋转一周检查叶片是否遮挡。托盘与电路分层，排水方向远离电池和接插件。'])

new('让底盘认准格心')
para('第一周先贴一个直角，用等重物代替花盆。底盘以 5–8 cm/s 起步，左右轮分别按编码器反馈调速，起停时逐渐改变速度。转弯靠两轮反向旋转，转完仍朝前行驶。')
head('怎样贴线、装探头')
para('黑线先取 15 mm 宽，每个格心贴 70 × 70 mm 的哑光黑方块。A1 与 B1 中间另贴一条横跨黑线的短标，沿行驶方向宽 12 mm、横向长 70 mm，只用来核对位置。')
para(['8 路灰度阵列横装在车底，探头中心线在轮轴前方 60 mm。以上页参考阵列为例，离地从 5 mm 开始调。装短遮光边，在直晒和阴影中分别校准。在',('红外发射管开启和关闭时分别采样',SUN),'，减小环境光影响。若黑白读数重叠，先改遮光和材料。'])
head('从一格到下一格')
table([['动作','程序判断与现场检查'],
['对准起点','把轮轴中点放在 A1，车头朝 A2，按确认键。保存当前格和车头朝向。出发前核对目标格在环线上，并确认前方是细线。'],
['识别下一格','循迹时按黑线偏移量调整左右轮速度。轮轴前进约 205 mm 后，阵列中间及两侧至少连续 6 路见黑，记录首次触发里程。'],
['停在格心','从触发处总共再走约 95 mm，提前减速。此时靠两轮里程直走。弯点最后约 25 mm 会看到白底，在这个限定区段允许暂时看不到线。'],
['转向找线','根据车头和下一格坐标算出转角。原地粗转，接近目标角时才允许锁定细线。掉头时略过中间方向。锁线失败或超时立即停车。'],
['防止错格','一次进入方块只计一次。转弯不计入直行里程。离开方块并锁线后重新计数。仅在 A1 与 B1 之间预期短标，漏标或多标都停机。']],[1.2,5.3],pad=90)
para('尺寸推算　探头刚看到下一块前沿时，轮轴已走 300 − 60 − 35 = 205 mm。剩余距离是 60 + 35 = 95 mm。两个数都要按实际安装位置、判定延迟和制动距离修正。',True,6)
head('先解决最容易出错的一步')
para('分别从两个方向进弯，检查轮轴是否对准方块中心。若转弯后总是偏向同一侧，先量停车误差，再调转角。直道、弯道和掉头分开记录，避免用调速掩盖定位偏差。')
new('让花盆决定何时移动')
para('选档键轮换植物，确认键保存。屏幕显示植物名、当前格、照度和下一步动作。长按确认键可发起一次有人看护的巡测。手机和网络均可断开。')
head('先实测现场能提供的光照')
para('从 A1 出发，沿环线逐格停车测光，再回到 A1。每格记录坐标、时间和照度。18 段合计 5.4 m，按 6 cm/s 计算，纯行驶约 90 秒，另加转向、减速与采样时间。日常无需每次走完整圈。')
para('用 VEML7700 先试 1/8 增益、25 ms 积分，按厂商说明进行强光修正。停车后等读数稳定，取 5 次新读数的中位数。饱和按过亮处理，通信失败按故障停车。传感器不能单独判断直射或散射，A1 的遮阴效果要现场核验。')
head('日常动作规则')
table([['条件','样机的处理方式'],
['启动条件','先试 08:00–17:00 运行。每 10 秒测一次，连续 3 次低于下限才寻光，连续 3 次高于上限才避光。区间内不动，夜间禁行。'],
['往哪边走','只参考 15 分钟内的读数，朝环线上最近的历史合格位置走。两边一样远或没有记录时，按第 1 页箭头方向走。途中不反复掉头。'],
['何时停下','到一格测一格，首个合格位置复测仍合格就停。读数变了就继续搜索。每格更新记录，历史值只决定出发方向。'],
['18 格都不合适','先选未超过上限的格子中最亮的一格。若全场过亮，就选最暗的一格。沿较短方向返回一次，复测、停车并提示仍需补光或遮阴。'],
['避免反复行驶','一次最多搜索 17 步、返回 9 步，共 7.8 m。达标后暂缓 10 分钟再寻光，持续过亮可提前避光。未达标则冷却 30 分钟，连续两轮失败后暂停并提示。']],[1.43,5.07],pad=86)
para('运行时段、读数有效期、等待时间和次数均为调试初值。演示可缩短等待时间，上机前恢复并核对日常设置。',True,5)
head('什么情况必须停机')
para('碰撞、卡轮、低电、时钟异常、超程未到点或找不到线时，关闭电机并保留故障提示。停电重启只恢复植物设置，清空旧地图，人工放回 A1 并核对朝向后再启动。')
new('三周制作与验收')
para('按 2026 年 12 月 16 日开工、2027 年 1 月 6 日展示倒排。每周留出时间复测。底盘稳定后再装花盆和外壳。')
table([['时间','要完成的工作','进入下一步的条件'],
['第 1 周\n12 月 16–22 日','定湿重和场地尺寸，采购关键件。先调直路与直角，再贴完整环线。用等重物验证两种行驶方向。','连续 3 圈无错格，每个方向至少跑 1 圈。抽测 10 次停车，轮轴中心偏差目标不超过 10 mm。'],
['第 2 周\n12 月 23–29 日','安装传感器和托盘，加入三档、巡测、时钟和故障停机。换真盆，移动灯光检验旧读数失效。','同一光场切换三档，各试 3 次。都能按规则停车，移灯后以现场读数为准。'],
['第 3 周\n12 月 30 日至\n1 月 5 日','固定线束、封壳，重新测光与循迹。安排白天连续运行及故障测试，预留最后两天修正。','有人看护下连续运行 8 小时。未错格、未漏水、无异常重启。记录用电与每次移动原因。']],[1.44,2.54,2.52],pad=92)
head('现场演示顺序')
para(['*先看三种选择。','把灯固定在 A5 一侧，A1 放遮阴板，确认 A3 的实测值能区分三档。巡测后用调试模式逐格开到 A3。依次演示原地停留、避光和寻光，每次从 A3 重新开始。若灯具照度不足，先实测亮、中、暗三处，仅在演示模式下调整各档区间。'])
para(['*再让原计划失效。','巡测后把灯移开，使原目标低于下限。检查车到达旧目标时会继续找。再遮住光源，验证没有合格格位时会结束搜索并显示原因。'])
head('无人运行前仍需验证')
para('在地面围挡内逐项测试触发防撞条、遮住循迹探头、模拟低电、断开照度计和重启。每次只制造一个故障，确认不再驱动、提示可读、恢复后不会自行起步。')
para('用最终整机测待机功耗和每次行驶耗电，覆盖计划离家时长并留出余量。轮子和转动部件与儿童、宠物隔离。未完成这些验证前，只在有人看护的环境中运行。')
head('如何判断它是否值得移动')
para('把另一只经比对的照度计固定在 A3，与车上探头等高，同步记录。比较同一时段两者处于目标区间的分钟数，同时记下移动次数和耗电。这个实验检验选位效果，生长变化要另做长期观察。')
doc.core_properties.title='能自己选位置的花盆'
doc.core_properties.subject='3 × 6 格室内寻光避光样机技术方案'
doc.core_properties.author='项目研发'
doc.core_properties.comments=''
doc.save(dest)
