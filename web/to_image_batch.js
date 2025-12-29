import { app } from "../../../scripts/app.js";

/**
 * 专门处理 ToImageBatch 节点的动态插槽管理
 */
app.registerExtension({
    name: "Comfy.ToImageBatchDynamicInputs",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        // 匹配后端定义的类名
        if (nodeData.name === "ToImageBatch") {
            
            const onConnectionsChange = nodeType.prototype.onConnectionsChange;
            nodeType.prototype.onConnectionsChange = function (type, index, connected, link_info) {
                if (onConnectionsChange) onConnectionsChange.apply(this, arguments);

                if (type === 1) {
                    const prefix = "image_";
                    const dataType = "IMAGE";
                    
                    const lastInput = this.inputs[this.inputs.length - 1];
                    
                    if (lastInput && lastInput.link !== null && lastInput.name.startsWith(prefix)) {
                        const lastNum = parseInt(lastInput.name.split("_")[1]);
                        const nextNum = lastNum + 1;
                        this.addInput(`${prefix}${nextNum}`, dataType);
                    }

                    while (this.inputs.length > 1) {
                        const idx = this.inputs.length - 1;
                        const current = this.inputs[idx];
                        const prev = this.inputs[idx - 1];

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