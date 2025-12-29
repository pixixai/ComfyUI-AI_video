import { app } from "../../../scripts/app.js";

/**
 * 专门处理 ShotsToStoryboard 节点的动态插槽管理
 */
app.registerExtension({
    name: "Comfy.StoryboardDynamicInputs",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name === "ShotsToStoryboard") {
            
            const onConnectionsChange = nodeType.prototype.onConnectionsChange;
            nodeType.prototype.onConnectionsChange = function (type, index, connected, link_info) {
                if (onConnectionsChange) onConnectionsChange.apply(this, arguments);

                // type 1 是输入插槽连接变化
                if (type === 1) {
                    const prefix = "shot_";
                    
                    // --- 1. 自动增加新插槽 ---
                    // 获取当前最后一个输入插槽
                    const lastInput = this.inputs[this.inputs.length - 1];
                    
                    // 如果最后一个插槽被连上了，就加一个新的
                    if (lastInput && lastInput.link !== null && lastInput.name.startsWith(prefix)) {
                        const lastNum = parseInt(lastInput.name.split("_")[1]);
                        const nextNum = lastNum + 1;
                        this.addInput(`${prefix}${nextNum}`, "SHOT");
                    }

                    // --- 2. 自动清理末尾多余的空插槽 ---
                    // 逻辑：如果最后两个插槽都是空的，且插槽总数 > 1，则删除最末尾的一个
                    // 我们循环检查，直到末尾只剩下一个空的、或者遇到有连接的插槽为止
                    while (this.inputs.length > 1) {
                        const idx = this.inputs.length - 1;
                        const current = this.inputs[idx];
                        const prev = this.inputs[idx - 1];

                        // 如果最末尾两个插槽都是空的，删除最末尾那个
                        if (current.link === null && prev.link === null && current.name.startsWith(prefix)) {
                            this.removeInput(idx);
                        } else {
                            break;
                        }
                    }
                }
            };
        }
    }
});