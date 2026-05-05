import networkx as nx
import matplotlib.pyplot as plt
from .ast_nodes import *


COLORS = {
    'operator':  '#E57373',
    'number':    '#81C784',
    'bool':      '#64B5F6',
    'ident':     '#FFD54F',
    'keyword':   '#BA68C8',
    'block':     '#90A4AE',
    'function':  '#FF8A65',
    'default':   '#E0E0E0',
}


def _node_color(node: ASTNode) -> str:
    if isinstance(node, (BinaryOp, UnaryOp)):
        return COLORS['operator']
    if isinstance(node, NumberLiteral):
        return COLORS['number']
    if isinstance(node, BoolLiteral):
        return COLORS['bool']
    if isinstance(node, Identifier):
        return COLORS['ident']
    if isinstance(node, (IfStatement, WhileStatement, PrintStatement, ReturnStatement)):
        return COLORS['keyword']
    if isinstance(node, (Block, Program)):
        return COLORS['block']
    if isinstance(node, (FunctionDecl, FunctionCall)):
        return COLORS['function']
    if isinstance(node, Assignment):
        return COLORS['ident']
    return COLORS['default']


def _node_label(node: ASTNode) -> str:
    if isinstance(node, NumberLiteral):
        v = int(node.value) if node.value == int(node.value) else node.value
        return str(v)
    if isinstance(node, BoolLiteral):
        return str(node.value).lower()
    if isinstance(node, Identifier):
        return node.name
    if isinstance(node, BinaryOp):
        return node.op
    if isinstance(node, UnaryOp):
        return f"u{node.op}"
    if isinstance(node, Assignment):
        return f"{node.name} ="
    if isinstance(node, IfStatement):
        return "if"
    if isinstance(node, WhileStatement):
        return "while"
    if isinstance(node, PrintStatement):
        return "print"
    if isinstance(node, ReturnStatement):
        return "return"
    if isinstance(node, Block):
        return "{ }"
    if isinstance(node, Program):
        return "Program"
    if isinstance(node, FunctionDecl):
        return f"func {node.name}"
    if isinstance(node, FunctionCall):
        return f"{node.name}()"
    return type(node).__name__


def _get_children(node: ASTNode) -> list[ASTNode]:
    children = []
    if isinstance(node, Program):
        children = node.statements
    elif isinstance(node, Block):
        children = node.statements
    elif isinstance(node, BinaryOp):
        children = [node.left, node.right]
    elif isinstance(node, UnaryOp):
        children = [node.operand]
    elif isinstance(node, Assignment):
        children = [node.value]
    elif isinstance(node, IfStatement):
        children = [node.condition, node.then_block]
        if node.else_block:
            children.append(node.else_block)
    elif isinstance(node, WhileStatement):
        children = [node.condition, node.body]
    elif isinstance(node, PrintStatement):
        children = [node.expression]
    elif isinstance(node, ReturnStatement):
        if node.expression:
            children = [node.expression]
    elif isinstance(node, FunctionDecl):
        children = [node.body]
    elif isinstance(node, FunctionCall):
        children = node.arguments
    return [c for c in children if c is not None]


def build_ast_graph(node: ASTNode):
    G = nx.DiGraph()
    counter = [0]

    def _add(n, parent_id=None):
        nid = counter[0]
        counter[0] += 1
        G.add_node(nid, label=_node_label(n), color=_node_color(n))
        if parent_id is not None:
            G.add_edge(parent_id, nid)
        for child in _get_children(n):
            _add(child, nid)

    _add(node)
    return G


def hierarchy_pos(G, root, width=1.0, vert_gap=0.25, vert_loc=0, xcenter=0.5):
    def _pos(G, node, width, vert_gap, vert_loc, xcenter, pos, parsed):
        pos[node] = (xcenter, vert_loc)
        parsed.add(node)
        children = [c for c in G.neighbors(node) if c not in parsed]
        if children:
            dx = width / len(children)
            nextx = xcenter - width / 2 - dx / 2
            for child in children:
                nextx += dx
                _pos(G, child, dx, vert_gap, vert_loc - vert_gap, nextx, pos, parsed)
        return pos
    return _pos(G, root, width, vert_gap, vert_loc, xcenter, {}, set())


def visualize_ast(node: ASTNode, title: str = "Abstract Syntax Tree"):
    G = build_ast_graph(node)
    if len(G.nodes()) == 0:
        print("Empty AST, nothing to visualize.")
        return

    pos = hierarchy_pos(G, root=0)
    labels = nx.get_node_attributes(G, 'label')
    colors = [G.nodes[n].get('color', COLORS['default']) for n in G.nodes()]

    plt.figure(figsize=(max(12, len(G.nodes()) * 1.2), 8))
    plt.title(title, fontsize=16, fontweight='bold', pad=20)

    nx.draw(G, pos,
            with_labels=True, labels=labels,
            node_size=2000, node_color=colors,
            font_size=11, font_weight='bold',
            arrows=True, arrowsize=15,
            edge_color='#555555', width=1.5,
            node_shape='o')

    import matplotlib.patches as mpatches
    legend_items = [
        mpatches.Patch(color=COLORS['operator'], label='Operators'),
        mpatches.Patch(color=COLORS['number'], label='Numbers'),
        mpatches.Patch(color=COLORS['ident'], label='Identifiers'),
        mpatches.Patch(color=COLORS['keyword'], label='Control Flow'),
        mpatches.Patch(color=COLORS['function'], label='Functions'),
        mpatches.Patch(color=COLORS['block'], label='Blocks'),
    ]
    plt.legend(handles=legend_items, loc='lower right', fontsize=9)
    plt.tight_layout()
    plt.show()
