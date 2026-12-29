"""ANSA 2026.1 typography and Qt catalog bindings for custom UI elements."""
import ctypes
import re
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
_QT = str(_ROOT / 'ribbonqt')
if _QT not in sys.path:
    sys.path.insert(0, _QT)
from PyQt5 import QtCore, QtGui, sip  # noqa: E402

_P = ctypes.c_void_p
_find_widget = ctypes.CDLL('Qt5Widgets.dll')['?find@QWidget@@SAPEAV1@_K@Z']
_find_widget.argtypes = [ctypes.c_uint64]
_find_widget.restype = _P

GROUP_CLASSES = {'B_MainRibbonSectionMoreButton'}
GROUP_FONT = QtGui.QFont()
GROUP_FONT.setFamilies(['IBM Plex Sans', 'Microsoft YaHei UI', 'Microsoft YaHei'])
GROUP_FONT.setPixelSize(14)
GROUP_FONT.setWeight(50)  # Normal, same as B_MainRibbonTabBar

# Runtime strings drawn by B_FileDialog that are not taken from ansa.qm.
# Mirrors Creo's "one term per concept" wording; values already in ansa.qm win.
_RUNTIME_ZH = {
    'Show filter (Ctrl+F)': '显示过滤器 (Ctrl+F)',
    'Show/Hide columns': '显示/隐藏列',
    'Hide tools': '隐藏工具',
    'Refresh': '刷新',
    'Search options': '搜索选项',
    'Search files': '搜索文件',
    'Go back': '后退',
    'Go forward': '前进',
    'Go up': '上一级',
    'Go to home directory': '转到主目录',
    'Enter bookmark name for the current path': '输入当前路径的书签名称',
    'Clear text': '清除文本',
    'Change the File / Folder View': '更改文件/文件夹视图',
    'Create New Folder': '新建文件夹',
    'Actions': '操作',
    'Toggle File Preview': '切换文件预览',
    'Bookmark this Path': '收藏此路径',
    'Edit Bookmarks': '编辑书签',
    'Bookmark Current Path': '收藏当前路径',
    'Search in': '搜索位置',
    'Close Tab': '关闭标签页',
    'Bookmark Options': '书签选项',
    'Delete bookmarks': '删除书签',
    'Rename': '重命名',
    'Delete': '删除',
    'Go to first page': '转到第一页',
    'Go to previous page': '转到上一页',
    'Go to next page': '转到下一页',
    'Go to last page': '转到最后一页',
    'Details View': '详细信息视图',
    'Show more (expand)\nShortcut: Shift + Mouse Middle and then move mouse cursor to the desired expanding direction.':
        '显示更多（展开）\n快捷键：按住 Shift + 鼠标中键，然后将光标移向需要展开的方向。',
    'Set which filter tools this button will show/hide': '设置此按钮显示或隐藏的过滤器工具',
    "On: Apply filter on each key press\nOff: Apply filter on 'Enter' key press":
        '开：每次按键时应用过滤\n关：按 Enter 键时应用过滤',
    'Distinguish lower from upper case letters': '区分大小写字母',
    'Auto highlight (select) the items that match\nApplicable to list views with multiple items selection':
        '自动高亮（选择）匹配项\n适用于可多选的列表视图',
    "Apply only on selected items\nTurns off 'Filter as you type' and 'Select filtered'\nApplicable to list views with multiple item selection":
        '仅对选中项应用\n关闭“输入时过滤”和“选择匹配项”\n适用于可多选的列表视图',
    'Show children of matched items (even if they do not match)\nApplicable to tree views':
        '显示匹配项的子项（即使子项不匹配）\n适用于树视图',
    'Inverts the selection (highlighted items)\nApplicable to list views with multiple item selection':
        '反选（高亮项）\n适用于可多选的列表视图',
    'Save the list view as text (csv or other) format': '将列表视图保存为文本（CSV 或其他）格式',
    'Selected items': '选中项',
    'Classic Folder / File List View': '经典文件夹/文件列表视图',
    'Select filtered': '选择匹配项',
    'Search on selected items only': '仅在选中项中搜索',
    'Show children': '显示子项',
    'Strings. Use comma (,) to combine or exclamation mark (!) for the inverse string.\nExample: a,b will show a or b strings.\nAlso operates with regular expressions.':
        '字符串过滤：用逗号 (,) 表示“或”，用感叹号 (!) 表示排除。\n示例：a,b 显示含 a 或 b 的项。\n也支持正则表达式。',
    'Find': '查找',
    '<< First': '« 首页',
    '< Previous': '‹ 上一页',
    'Next >': '下一页 ›',
    'Last >>': '末页 »',
}
_RECURSIVE_SEARCH = re.compile(r'^Recursive search in (.+)\.\nSearch with wildcards\.$')


def _in_file_dialog(obj):
    p = obj
    for _ in range(16):
        try:
            if p.metaObject().className() == 'B_FileDialog':
                return True
            p = p.parent()
        except (RuntimeError, TypeError, AttributeError, ValueError):
            return False
        if p is None:
            return False
    return False


def _zh(text, allow_translate=True):
    """Return a Chinese rendering of a runtime ANSA string, or None."""
    if not isinstance(text, str) or not text.strip():
        return None
    if re.search('[一-鿿]', text):
        return None
    if allow_translate:
        try:
            tr = QtCore.QCoreApplication.translate('all', text)
            if tr and tr != text and re.search('[一-鿿]', tr):
                return tr
        except (RuntimeError, TypeError, AttributeError):
            pass
    hit = _RUNTIME_ZH.get(text.strip())
    if hit:
        return hit
    m = _RECURSIVE_SEARCH.match(text)
    if m:
        return '在 ' + m.group(1) + ' 中递归搜索。\n支持通配符搜索。'
    return None


def _localize_runtime(obj):
    """Localize tooltips, placeholders and menu actions inside B_FileDialog only."""
    try:
        if not _in_file_dialog(obj):
            return
        c = obj.metaObject().className()
        if c == 'B_Label':
            _file_dialog_label(obj)
        # tooltips (B_ToolButton / B_PushButton / B_ButtonComboBox / ...)
        tip = obj.property('toolTip')
        if isinstance(tip, str) and tip and not re.search('[一-鿿]', tip):
            t = _zh(tip)
            if t:
                obj.setProperty('toolTip', t)
        # placeholder text (e.g. BookmarkEdit)
        ph = obj.property('placeholderText')
        if isinstance(ph, str) and ph and not re.search('[一-鿿]', ph):
            t = _zh(ph, allow_translate=False)
            if t:
                obj.setProperty('placeholderText', t)
        # bookmark context-menu actions and other B_Menu / QAction entries
        if c in ('QAction', 'B_Menu'):
            txt = obj.property('text')
            if isinstance(txt, str) and txt and not re.search('[一-鿿]', txt):
                t = _zh(txt)
                if t:
                    obj.setProperty('text', t)
                    try:
                        obj.setProperty('iconText', t)
                    except (RuntimeError, TypeError, AttributeError):
                        pass
        # pagination buttons (their captions are painted from the text property)
        if c in ('B_ToolButton', 'B_PushButton'):
            txt = obj.property('text')
            if isinstance(txt, str) and txt and not re.search('[一-鿿]', txt):
                t = _zh(txt, allow_translate=False)
                if t:
                    obj.setProperty('text', t)
        if c == 'B_ComboBox':
            _file_dialog_filter(obj)
    except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
        pass


def _is_mode_button(obj):
    # Icon above text in a dialog's mode bar. Exclude ordinary toolbars and ribbon.
    return (obj.metaObject().className() == 'B_ToolButton'
            and obj.property('toolButtonStyle') == 3
            and obj.parent() is not None
            and obj.parent().metaObject().className() == 'B_ButtonBar')


def _start_hint(obj):
    # Only the centered wide pixmap in StartPageWidget. Leave logos and user previews alone.
    if obj.parent() is None or obj.parent().metaObject().className() != 'StartPageWidget':
        return
    if obj.property('alignment') != 132 or obj.property('text') or obj.property('width') < 150:
        return
    source = 'Drop files here to open'
    text = QtCore.QCoreApplication.translate('all', source)
    if not text or text == source:
        return
    old = obj.property('pixmap')
    if not isinstance(old, QtGui.QPixmap) or old.isNull() or old.cacheKey() == obj.property('_localized_hint'):
        return
    ratio = old.devicePixelRatio()
    font = QtGui.QFont(GROUP_FONT)
    font.setWeight(QtGui.QFont.Normal)
    width = QtGui.QFontMetrics(font).horizontalAdvance(text) + 54
    pix = QtGui.QPixmap(round(width * ratio),round(40 * ratio))
    pix.setDevicePixelRatio(ratio)
    pix.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(pix)
    try:
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setFont(font)
        color = obj.property('palette').color(QtGui.QPalette.WindowText)
        color.setAlpha(220)
        painter.setPen(color)
        painter.drawText(QtCore.QRect(42,0,width-42,40),QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft,text)
        color.setAlpha(115)
        painter.setPen(QtGui.QPen(color,2,QtCore.Qt.SolidLine,QtCore.Qt.RoundCap,QtCore.Qt.RoundJoin))
        for coords in [(16,7,16,23),(10,17,16,23),(16,23,22,17),(4,23,4,29),(4,29,28,29),(28,29,28,23)]:
            painter.drawLine(*coords)
    finally:
        painter.end()
    obj.setProperty('pixmap',pix)
    obj.setProperty('_localized_hint',pix.cacheKey())


def _set_caption(obj, kind):
    # Never modify QComboBox data, numeric text, input validators or solver IDs.
    if kind == 'B_EmbeddedLabel':
        value = obj.property('text')
        if isinstance(value,str) and value.strip() in ('Sets ids =','Sets ids=','All Sets','All Sets except ids =','All Sets except ids=', 'Max diameter','Min diameter','distance=','expand level =','expand level='):
            tr = QtCore.QCoreApplication.translate('all', value.strip())
            if tr and tr != value.strip():
                obj.setProperty('text', tr)
    elif obj.property('editable'):
        tip = obj.property('toolTip')
        if isinstance(tip, str) and tip.startswith('<table><tr><td><b>Sets ids='):
            tr = QtCore.QCoreApplication.translate('all', tip)
            if tr and tr != tip:
                obj.setProperty('toolTip',tr)


def _editor_help(obj):
    # Some combo entries are also ANSA expression tokens. Preserve model and edit roles.
    if obj.metaObject().className() != 'B_LineEdit':
        return
    parent = obj.parent()
    if parent is None or parent.metaObject().className() != 'B_ComboBox':
        return
    value = obj.property('text')
    current = obj.property('toolTip') or ''
    previous = obj.property('_ansa_term_help')
    if current and current != previous:
        return
    if value not in ('Auto','auto','existing','current','create new per volume',
                     'create new per solid','create new per part','create new','use existing'):
        if previous and current == previous:
            obj.setProperty('toolTip','')
            obj.setProperty('_ansa_term_help','')
        return
    localized = QtCore.QCoreApplication.translate('all', value)
    if localized and localized != value:
        hint = localized + ' (' + value + ')'
        if hint != current:
            obj.setProperty('_ansa_term_help',hint)
            obj.setProperty('toolTip',hint)


def _file_dialog_label(obj):
    # B_FileDialog composes the count labels at runtime ("total 35", "selected 0").
    value = obj.property('text')
    if not isinstance(value, str):
        return
    match = re.match(r'^(total|selected) (\d+)$', value)
    if not match:
        return
    source = match.group(1)
    localized = QtCore.QCoreApplication.translate('all', source)
    if localized and localized != source:
        obj.setProperty('text', localized + ' ' + match.group(2))


def _file_dialog_search(obj):
    # Placeholder is built at runtime as "Search in <folder>".
    value = obj.property('placeholderText')
    if not isinstance(value, str) or not value.startswith('Search in '):
        return
    target = '在 ' + value[len('Search in '):] + ' 中搜索'
    if value != target:
        obj.setProperty('placeholderText', target)


# Native child of the file dialog, with mouse events passed through to the combo.
class _FilterCaption(QtGui.QRasterWindow):
    def __init__(self, owner):
        super().__init__(owner)
        self.setFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowTransparentForInput | QtCore.Qt.WindowDoesNotAcceptFocus)
        self.caption = ''
    def paintEvent(self, event):
        if not self.caption:
            return
        p = QtGui.QPainter(self)
        try:
            p.fillRect(0,0,self.width(),self.height(),self.bg)
            p.setFont(self.font)
            p.setPen(self.fg)
            text = p.fontMetrics().elidedText(self.caption,QtCore.Qt.ElideRight,self.width()-4)
            p.drawText(2,0,self.width()-4,self.height(),QtCore.Qt.AlignVCenter|QtCore.Qt.AlignLeft,text)
        finally:
            p.end()

_captions = {}
def _file_dialog_filter(obj):
    if obj.objectName() != 'mp_filterComboBox' or obj.property('editable'):
        return
    key = int(sip.unwrapinstance(obj))
    cap = _captions.get(key)
    if cap is not None and sip.isdeleted(cap):
        _captions.pop(key,None)
        cap = None
    value = obj.property('currentText') or ''
    prefix = 'All Supported Files ('
    name,sep,ext = value.partition(' (')
    zh = {'All Supported Files':'所有支持的文件','All Files':'所有文件','ANSA_DB':'ANSA 数据库'}.get(name.strip())
    if not zh and name.lower().startswith('all ') and name.lower().endswith(' files'):
        zh = '所有 '+name[4:-6]+' 文件'
    if not obj.property('visible') or not zh:
        if cap is not None:
            cap.hide()
        return
    owners = {int(_find_widget(int(w.winId())) or 0):w for w in QtGui.QGuiApplication.topLevelWindows() if w.isVisible() and w.title() in ('打开','另存为','导入','Open','Save As','Input')}
    a = obj
    pos = QtCore.QPoint()
    for _ in range(22):
        if a is None:
            return
        owner = owners.get(int(sip.unwrapinstance(a)))
        if owner is not None:
            break
        pos += a.property('pos')
        a = a.parent()
    else:
        return
    if cap is None:
        cap = _FilterCaption(owner)
        _captions[key] = cap
        def cleanup(*args):
            item = _captions.pop(key,None)
            if item is not None and not sip.isdeleted(item):
                item.hide()
                item.deleteLater()
        obj.destroyed.connect(cleanup)

    palette = obj.property('palette')
    cap.bg = palette.color(QtGui.QPalette.Base)
    cap.fg = palette.color(QtGui.QPalette.Text)
    cap.font = obj.property('font')
    cap.caption = zh+sep+ext
    cap.setGeometry(pos.x()+3,pos.y()+3,max(1,obj.property('width')-22),max(1,obj.property('height')-6))
    cap.show()
    cap.update()

def _info_zh(line):
    exact = {'Generating code...':'正在生成代码…','Starting ANSA ...':'正在启动 ANSA…','Code generation completed.':'代码生成完成。','Open file: Aborted':'已取消打开文件','Open file: Aborted.':'已取消打开文件。'}
    s = line.strip()
    result = exact.get(s)
    if result is None:
        for source,zh in [('Reading script from: ','正在读取脚本：'),('Reading file ','正在读取文件 '),('Opening file ','正在打开文件 '),('Loading file ','正在加载文件 '),('Writing file ','正在写入文件 '),('Saving file ','正在保存文件 ')]:
            if s.startswith(source):
                result = zh+s[len(source):]
                break
    m = re.fullmatch(r'(Open file|Save file|Input|Output|Merge) completed:\s*([0-9.]+)\s*sec\.?',s)
    if m:
        result = {'Open file':'打开文件','Save file':'保存文件','Input':'导入','Output':'导出','Merge':'合并'}[m[1]]+'完成，耗时 '+m[2]+' 秒'
    m = re.fullmatch(r'Select (SOLID|SHELL|GRID|NODE|ELEMENT|FACE|PART|POINT|CURVE)S?([.: ]*)',s)
    if m:
        result = '请选择'+dict(SOLID='实体单元',SHELL='壳单元',GRID='节点',NODE='节点',ELEMENT='单元',FACE='面',PART='零件',POINT='点',CURVE='曲线')[m[1]]+m[2]
    return line.replace(s,result,1) if result else line

def _info_update(doc):
    if sip.isdeleted(doc) or doc.property('_zh_busy'):
        return
    doc.setProperty('_zh_busy',True)
    try:
        block = doc.lastBlock()
        for _ in range(100):
            if not block.isValid():
                break
            raw = block.text()
            new = _info_zh(raw)
            if new != raw:
                cur = QtGui.QTextCursor(block)
                cur.movePosition(QtGui.QTextCursor.EndOfBlock,QtGui.QTextCursor.KeepAnchor)
                cur.insertText(new)
            block = block.previous()
    finally:
        doc.setProperty('_zh_busy',False)

def _bind_info(obj):
    if obj.objectName() != 'Ansa Info' or not obj.property('readOnly'):
        return
    doc = obj.findChild(QtGui.QTextDocument)
    if doc is None or doc.property('_zh_bound'):
        return
    timer = QtCore.QTimer(doc)
    timer.setSingleShot(True)
    timer.timeout.connect(lambda: _info_update(doc))
    doc.contentsChanged.connect(lambda: timer.start(90) if not sip.isdeleted(doc) and not doc.property('_zh_busy') else None)
    doc.setProperty('_zh_bound',True)
    timer.start(50)


# Read-only popup geometry. Never change a row or the current filter.
def _filter_rows(view):
    if not view.inherits('QListView') or not view.property('visible'):
        return
    a = view
    for _ in range(7):
        if a is None:
            return
        if a.objectName() == 'mp_filterComboBox':
            break
        a = a.parent()
    else:
        return
    sel = view.findChild(QtCore.QItemSelectionModel)
    if sel is None or sel.model() is None:
        return
    viewport = view.findChild(QtCore.QObject,'qt_scrollarea_viewport')
    if viewport is None:
        return
    parent = view.parent()
    owner = next((w for w in QtGui.QGuiApplication.topLevelWindows() if w.isVisible() and _find_widget(int(w.winId())) == int(sip.unwrapinstance(parent))),None)
    if owner is None:
        return
    rectfn = ctypes.CDLL('Qt5Widgets.dll')['?visualRect@QListView@@UEBA?AVQRect@@AEBVQModelIndex@@@Z']
    rectfn.argtypes = [_P,_P,_P]
    rectfn.restype = _P
    model = sel.model()
    for row in range(min(100,model.rowCount())):
        idx = model.index(row,0)
        val = idx.data()
        if not isinstance(val,str):
            continue
        name,sep,ext = val.partition(' (')
        zh = {'All Supported Files':'所有支持的文件','All Files':'所有文件','ANSA_DB':'ANSA 数据库'}.get(name.strip())
        if not zh and name.lower().startswith('all ') and name.lower().endswith(' files'):
            zh = '所有 '+name[4:-6]+' 文件'
        if not zh:
            continue
        key = (int(sip.unwrapinstance(view)),row)
        cap = _captions.get(key)
        if cap is not None and sip.isdeleted(cap):
            cap = None
        rect = QtCore.QRect()
        rectfn(int(sip.unwrapinstance(view)),int(sip.unwrapinstance(rect)),int(sip.unwrapinstance(idx)))
        if rect.top()<0 or rect.bottom()>=viewport.property('height') or rect.height()<10:
            if cap is not None:
                cap.hide()
            continue
        if cap is None:
            cap = _FilterCaption(owner)
            _captions[key] = cap
            view.destroyed.connect(lambda *_,k=key:_captions.pop(k,None))
        pal = view.property('palette')
        active = sel.currentIndex().row()==row
        cap.bg = pal.color(QtGui.QPalette.Highlight if active else QtGui.QPalette.Base)
        cap.fg = pal.color(QtGui.QPalette.HighlightedText if active else QtGui.QPalette.Text)
        cap.font = view.property('font')
        cap.caption = zh+sep+ext
        pos = view.property('pos')+viewport.property('pos')+rect.topLeft()
        cap.setGeometry(pos.x(),pos.y(),viewport.property('width'),rect.height())
        cap.show()
        cap.update()


def _apply(obj):
    try:
        _localize_runtime(obj)
        kind = obj.metaObject().className()
        if kind == 'InfoView':
            _bind_info(obj)
            return
        if kind == 'B_Label':
            _start_hint(obj)
            _file_dialog_label(obj)
            return
        if kind == 'B_ButtonLineEdit':
            _file_dialog_search(obj)
            return
        if kind == 'B_ButtonComboBox':
            _file_dialog_filter(obj)
            return
        if kind in ('B_EmbeddedLabel','B_ComboBox'):
            _set_caption(obj,kind)
            return
        if kind not in GROUP_CLASSES and (kind != 'B_ToolButton' or not _is_mode_button(obj)):
            return
        if obj.property('_an_font') == 'tab':
            return
        if _is_mode_button(obj):
            # Use the same regular 14 px as the containing dialog, preserving geometry.
            font = QtGui.QFont(GROUP_FONT)
            font.setStyleName('Regular')
            obj.setProperty('font', font)
        else:
            obj.setProperty('font', GROUP_FONT)
        obj.setProperty('_an_font', 'tab')
    except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
        pass


# Display-only fallback for lazily built ribbon menus. Keep native command IDs intact.
def _menu_key(text):
    return re.sub(r'\s*([/-])\s*',r'\1',' '.join(text.split())).casefold()

def _menu_lookup(text):
    if not isinstance(text,str) or not text.isascii() or not 1<len(text)<76:
        return None
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 ./()\n\r_-]*',text) or '..' in text:
        return None
    tr=QtCore.QCoreApplication.translate
    key=_menu_key(text)
    for s in dict.fromkeys((text,' '.join(text.split()),key,key.title(),key.capitalize(),key.upper())):
        t=tr('all',s)
        if t and re.search('[一-鿿]',t):
            return t.replace('\n','')
    return _compose_ribbon(key)

def _compose_ribbon(key):
    # Only compose attested engineering noun phrases. Unknown acronyms are never guessed.
    nouns={'face pairs':'面配对','face pair':'面配对','face':'面','faces':'面','curves':'曲线',
           'points':'点','edges':'边','nodes':'节点','elements':'单元','parts':'零件',
           'surfaces':'曲面','volumes':'体','solids':'实体单元','shells':'壳单元',
           'shell elements':'壳单元','solid elements':'实体单元','holes':'孔','layers':'层',
           'constraints':'约束','connections':'连接','connection points':'连接点',
           'cnctn pts':'连接点','adh faces':'胶接面','adhesive':'胶接','bolt':'螺栓',
           'seamline':'接缝线','hexas':'六面体','pentas':'五面体','tetras':'四面体',
           'hexas/pentas':'六面体/五面体','polygons':'多边形','quads':'四边形',
           'trias':'三角形','fe':'有限元','geom.':'几何','geometry':'几何','mesh':'网格',
           'mesh quality':'网格质量','parameters':'参数','groups':'组','sets':'集合',
           'materials':'材料','properties':'属性','macros':'宏区域','planes':'平面'}
    for token in ('curve','point','edge','node','element','part','surface','volume','solid','shell',
                  'shell element','solid element','hole','layer','constraint','connection','connection point',
                  'group','set','material','macro','plane','polygon','quad','tria','hexa','penta','tetra'):
        nouns[token]=nouns[token+'s']
    nouns['property']=nouns['properties']
    m=re.fullmatch(r'(multi|multiple|single)[ -](.+)',key)
    if m and m[2] in nouns:
        if m[2] in ('face pair','face pairs'):
            return ('单组' if m[1]=='single' else '多组')+'面配对'
        return ('单' if m[1]=='single' else '多')+nouns[m[2]]
    a,sep,b=key.partition(' to ')
    if sep and a in nouns and b in nouns:
        return nouns[a]+'转'+nouns[b]
    verbs={'create':'创建','select':'选择','edit':'编辑','modify':'修改','delete':'删除',
           'show':'显示','hide':'隐藏','merge':'合并','split':'拆分','check':'检查',
           'align':'对齐','project':'投影','copy':'复制','move':'移动','refine':'细化',
           'remove':'移除','by':'按','from':'来自'}
    a,sep,b=key.partition(' ')
    if a in verbs and b in nouns:
        return verbs[a]+nouns[b]
    return None

# Collect only unresolved built-in, unnamed ribbon commands in memory, never file paths.
_unresolved_ribbon=set()
def _ribbon_popup(menu):
    if menu.metaObject().className() not in ('MBMenu','B_Menu','QMenu'):
        return
    if QtCore.QCoreApplication.translate('all','Geometry')!='几何':
        return
    p=menu
    for _ in range(24):
        if p is None:
            return
        if p.metaObject().className() in ('AnsaRibbon','AnsaRibbonButton','AnsaRibbonSection','AnsaRibbonToolset','B_MainRibbonSectionMoreButton'):
            break
        p=p.parent()
    else:
        return
    for a in menu.findChildren(QtCore.QObject):
        if a.metaObject().className()!='QAction' or a.objectName():
            continue
        text=a.property('text')
        if not text or not isinstance(text,str) or not text.isascii():
            continue
        # ANSA already paints exact translations. Never alter those actions.
        exact=QtCore.QCoreApplication.translate('all',text)
        if exact and re.search('[一-鿿]',exact):
            continue
        zh=_menu_lookup(text)
        if not zh:
            if len(_unresolved_ribbon)<500 and re.fullmatch(r'[A-Za-z][A-Za-z .()\n-]{2,60}',text):
                _unresolved_ribbon.add(' '.join(text.split()))
            continue
        for prop in ('toolTip','iconText','text'):
            val=a.property(prop)
            if isinstance(val,str) and _menu_key(val)==_menu_key(text):
                a.setProperty(prop,zh)

# ANSA can build hover text from the original command instead of QAction.text().
def _ribbon_tip(obj):
    kind=obj.metaObject().className()
    if kind not in ('QTipLabel','QLabel','B_Label','B_EmbeddedLabel','B_ToolTipLabel'):
        return
    raw=obj.property('text')
    if not isinstance(raw,str) or not raw or len(raw)>4096 or not re.search('[a-zA-Z]',raw):
        return
    p=obj
    for _ in range(10):
        if p is None:
            return
        if 'tooltip' in p.metaObject().className().lower() or p.metaObject().className()=='QTipLabel':
            break
        p=p.parent()
    else:
        return
    if QtCore.QCoreApplication.translate('all','Geometry')!='几何':
        return
    # Translate only a short heading. Preserve markup and body text.
    m=re.match(r'((?:\s*<[^>]+>)*[ \t]*)([A-Za-z][A-Za-z0-9 ./()_-]{1,74})(?=<|\r|\n|$)',raw)
    if m:
        zh=_menu_lookup(m[2])
        if zh:
            obj.setProperty('text',raw[:m.start(2)]+zh+raw[m.end(2):])

class GroupLabelFont(QtCore.QObject):
    def eventFilter(self, obj, event):
        et = event.type()
        if et == QtCore.QEvent.Show:
            try:
                _ribbon_popup(obj)
                _ribbon_tip(obj)
            except (RuntimeError,TypeError,AttributeError,ValueError,OverflowError):
                pass
        if et in (QtCore.QEvent.Hide, QtCore.QEvent.Move, QtCore.QEvent.UpdateLater) and obj.objectName() == 'mp_filterComboBox':
            try:
                _file_dialog_filter(obj)
            except (RuntimeError,TypeError,ValueError,AttributeError):
                pass
        if et == QtCore.QEvent.Paint and obj.objectName() == 'qt_scrollarea_viewport':
            try:
                _filter_rows(obj.parent())
            except (RuntimeError,TypeError,ValueError,AttributeError,OSError,OverflowError):
                pass
        if et == QtCore.QEvent.ToolTip or et == QtCore.QEvent.Enter:
            try:
                _editor_help(obj)
            except (RuntimeError, TypeError, AttributeError):
                pass
        elif et in (QtCore.QEvent.Show, QtCore.QEvent.Polish, QtCore.QEvent.PolishRequest,
                  QtCore.QEvent.UpdateRequest, QtCore.QEvent.Resize):
            _apply(obj)
        return False


def _bind_title(win, root):
    if root.metaObject().className() != 'AnsaMainWindow' or win.property('_ansa_caption_bound'):
        return
    source = 'ANSA 2026.1 Base Release'
    caption = QtCore.QCoreApplication.translate('all', source)
    if not caption or caption == source:
        return
    # Localize only the fixed product prefix. Preserve paths, progress and dirty flags.
    def update(value):
        try:
            if (value == source or value.startswith(source + ' (')) and win.title() == value:
                win.setTitle(caption + value[len(source):])
        except RuntimeError:
            return
    win.windowTitleChanged.connect(update)
    win.setProperty('_ansa_caption_bound', True)
    update(win.title())


def _sweep():
    try:
        for win in QtGui.QGuiApplication.topLevelWindows():
            if not win.isVisible():
                continue
            addr = _find_widget(int(win.winId()))
            if not addr:
                continue
            try:
                root = sip.wrapinstance(addr, QtCore.QObject)
            except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
                continue
            _bind_title(win, root)
            for obj in root.findChildren(QtCore.QObject):
                try:
                    _localize_runtime(obj)
                    if obj.metaObject().className() in ('InfoView','B_MainRibbonSectionMoreButton','B_ToolButton','B_Label','B_EmbeddedLabel','B_ButtonLineEdit','B_ButtonComboBox'):
                        _apply(obj)
                except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
                    pass
    except Exception:
        pass


def _sweep_dialogs():
    """Localize a B_FileDialog window after it opens (its actions are created late)."""
    try:
        for win in QtGui.QGuiApplication.topLevelWindows():
            if not win.isVisible():
                continue
            addr = _find_widget(int(win.winId()))
            if not addr:
                continue
            try:
                root = sip.wrapinstance(addr, QtCore.QObject)
            except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
                continue
            try:
                if root.metaObject().className() != 'B_DockWidget':
                    continue
                for obj in root.findChildren(QtCore.QObject):
                    try:
                        _localize_runtime(obj)
                    except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
                        pass
            except (RuntimeError, TypeError, AttributeError, ValueError, OverflowError):
                pass
    except Exception:
        pass


# Keep the already laid-out geometry ribbon visible through ANSA's startup rebuild.
# Use this window's initial dimensions so DPI, font settings and compact layouts survive.
class _RibbonStartup(QtCore.QObject):
    def __init__(self, app):
        super().__init__(app)
        self.panel = None
        self.sections = []
        self.held = False
        self.done = False
        self.poll = QtCore.QTimer(self)
        self.poll.setInterval(35)
        self.poll.timeout.connect(self.check)
        self.limit = QtCore.QTimer(self)
        self.limit.setSingleShot(True)
        self.limit.timeout.connect(self.finish)
        for w in QtGui.QGuiApplication.topLevelWindows():
            if not w.isVisible():
                continue
            addr = _find_widget(int(w.winId()))
            if not addr:
                continue
            root = sip.wrapinstance(addr,QtCore.QObject)
            for panel in root.findChildren(QtCore.QObject,'Geometry'):
                if panel.metaObject().className() != 'AnsaRibbonToolset' or not panel.property('visible') or not panel.property('updatesEnabled'):
                    continue
                sections = []
                for name in ('Direct','Clean Up'):
                    candidates = [s for s in panel.findChildren(QtCore.QObject,name) if s.metaObject().className() == 'AnsaRibbonSection' and s.property('visible')]
                    if len(candidates)==1:
                        sections.append((candidates[0],candidates[0].property('width')))
                if len(sections)!=2:
                    continue
                self.panel = panel
                self.sections = sections
                self.width = panel.property('width')
                for section,_ in sections:
                    section.installEventFilter(self)
                self.limit.start(3000)
                return

    def eventFilter(self,obj,event):
        if not self.done and not self.held and event.type()==QtCore.QEvent.Resize:
            try:
                if any(s is obj and obj.property('width') < width*0.8 for s,width in self.sections):
                    if not self.panel.property('updatesEnabled'):
                        self.finish()
                    else:
                        self.held = True
                        self.poll.start()
                        self.panel.setProperty('updatesEnabled',False)
            except (RuntimeError,TypeError,AttributeError):
                self.finish()
        return False

    def check(self):
        try:
            if (not self.panel.property('visible') or self.panel.property('width')!=self.width
                    or any(sip.isdeleted(s) for s,_ in self.sections)):
                self.finish()
            elif all(s.property('width')>=width for s,width in self.sections):
                # A second layout pass can follow the first. Keep observing until the deadline.
                self.poll.stop()
                self.held = False
                self.panel.setProperty('updatesEnabled',True)
        except (RuntimeError,TypeError,AttributeError):
            self.finish()

    def finish(self):
        if self.done:
            return
        self.done = True
        self.poll.stop()
        self.limit.stop()
        if self.held and not sip.isdeleted(self.panel):
            self.panel.setProperty('updatesEnabled',True)
        for section,_ in self.sections:
            if not sip.isdeleted(section):
                section.removeEventFilter(self)
        self.panel = None
        self.sections = []


_app = QtCore.QCoreApplication.instance()
if isinstance(_app, QtGui.QGuiApplication):
    # 2026-12-29: _RibbonStartup disabled. It called panel.setUpdatesEnabled(False) to
    # "hold" the geometry ribbon through ANSA's startup rebuild, but ANSA paints that
    # ribbon through a path that ignores QWidget updatesEnabled: the area went BLANK for
    # ~1.1 s and then repainted. Frame capture + A/B tests showed: with _RibbonStartup
    # only, blank frames return; without it, no blank frames.
    # See i18n/启动空白修复_20261229.md (evidence: i18n/evidence/startup_fix_20261229/).
    _startup_layout = None
    _style = GroupLabelFont()
    _app.installEventFilter(_style)
    for _delay in (0, 900, 2500):
        QtCore.QTimer.singleShot(_delay, _sweep)
    _dialog_timer = QtCore.QTimer(_app)
    _dialog_timer.timeout.connect(_sweep_dialogs)
    _dialog_timer.start(1000)
