// Docusaurus admonition (:::tip / :::info / :::warning / :::danger) -> callout
//
// 源文件已统一为 remark-directive 规范写法：:::kind 或 :::kind[自定义标题]
// （Docusaurus 的 `:::kind 标题` 变体已在内容层归一，见 ARCHITECTURE §2.3）
//
// remark-directive v4 的实际行为（实测）：
//   `:::warning[时效性提示]\n正文\n:::`
//   -> name="warning", attributes={}, children=[paragraph("时效性提示"), paragraph("正文")]
//   即标题被解析为 children 的**第一个段落**，不在 attributes.label 里。
//
// 所以：第一个段落若是纯文本 -> 当标题提取，加 .adm-title。
import { visit } from 'unist-util-visit';

const KNOWN = new Set(['tip', 'note', 'info', 'warning', 'caution', 'danger']);

/** 判断一个段落节点是否为「纯文本」——标题候选 */
function isPlainTitle(node) {
  if (!node || node.type !== 'paragraph' || !node.children?.length) return false;
  return node.children.every((c) => c.type === 'text' && !c.value.includes('\n'));
}

export default function remarkAdmonitions() {
  return (tree) => {
    visit(tree, 'containerDirective', (node) => {
      const name = (node.name || '').toLowerCase();
      if (!KNOWN.has(name)) return;

      // 类型归一：caution -> warning，note -> info（与 Docusaurus 视觉一致）
      const kind = name === 'caution' ? 'warning' : name === 'note' ? 'info' : name;

      const data = node.data || (node.data = {});
      data.hName = 'div';
      data.hProperties = { className: ['adm', `adm-${kind}`] };

      // attributes.label（旧行为）
      const attrLabel = node.attributes && node.attributes.label;
      if (attrLabel) {
        node.children.unshift({
          type: 'paragraph',
          data: { hName: 'p', hProperties: { className: ['adm-title'] } },
          children: [{ type: 'text', value: attrLabel }],
        });
        return;
      }

      // v4 实际行为：标题是 children[0]
      const first = node.children[0];
      if (isPlainTitle(first)) {
        first.data = first.data || {};
        first.data.hName = 'p';
        first.data.hProperties = { className: ['adm-title'] };
      }
    });
  };
}
