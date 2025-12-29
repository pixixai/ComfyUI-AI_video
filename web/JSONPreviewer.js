import { app } from "../../scripts/app.js";

// 动态加载 html-to-image 库
const loadHtmlToImage = () => {
    return new Promise((resolve, reject) => {
        if (window.htmlToImage) {
            resolve(window.htmlToImage);
            return;
        }
        const script = document.createElement("script");
        script.src = "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.js";
        script.onload = () => resolve(window.htmlToImage);
        script.onerror = reject;
        document.head.appendChild(script);
    });
};

app.registerExtension({
    name: "AI-Video.JSONPreviewer",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "JSONPreviewer") {
            
            const onExecuted = nodeType.prototype.onExecuted;
            nodeType.prototype.onExecuted = function (message) {
                onExecuted?.apply(this, arguments);

                // 1. 创建或获取容器
                let container = this.widgets?.find(w => w.name === "json_preview_container");
                if (!container) {
                    const el = document.createElement("div");
                    el.style.cssText = `
                        position: relative;
                        display: grid;
                        gap: 16px;
                        padding: 16px;
                        background: #111;
                        border-radius: 8px;
                        border: 1px solid #333;
                        height: auto;
                        overflow: hidden; 
                        box-sizing: border-box;
                    `;
                    container = this.addDOMWidget("json_preview_container", "HTML", el);
                }

                const dom = container.element;
                
                if (message?.json_data && Array.isArray(message.json_data)) {
                    dom.innerHTML = ""; 

                    // 获取参数
                    const paramColumns = Array.isArray(message.columns) ? message.columns[0] : (message.columns || 4);
                    const itemCount = message.json_data.length;

                    // --- 智能列数计算 ---
                    const effectiveColumns = (itemCount < paramColumns) ? Math.max(1, itemCount) : paramColumns;

                    // 布局常量
                    const unitWidth = 280; 
                    const gap = 16;
                    const padding = 32; 
                    
                    // --- 设置 Grid 布局 ---
                    if (itemCount < paramColumns) {
                        dom.style.gridTemplateColumns = `repeat(${effectiveColumns}, 1fr)`;
                    } else {
                        dom.style.gridTemplateColumns = `repeat(auto-fill, minmax(${unitWidth}px, 1fr))`;
                    }

                    // 2. 生成内容卡片
                    message.json_data.forEach((item) => {
                        const card = document.createElement("div");
                        card.style.cssText = `
                            display: flex; flex-direction: column;
                            background: #222; border-radius: 6px;
                            border: 1px solid #444; padding: 12px;
                            gap: 10px; height: fit-content;
                            box-sizing: border-box;
                            min-width: 0; 
                        `;

                        let innerHTML = "";
                        const entries = Object.entries(item);
                        entries.forEach(([key, value], idx) => {
                            const isLast = idx === entries.length - 1;
                            const divider = !isLast ? `<div style="margin-top:8px; border-bottom:1px dashed #333;"></div>` : "";
                            innerHTML += `
                                <div style="display:flex; flex-direction:column; gap:4px;">
                                    <div style="color:#00ff88; font-weight:bold; font-size:11px; text-transform: uppercase; letter-spacing:0.5px;">[ ${key} ]</div>
                                    <div style="color:#efefef; font-size:11.5px; line-height:1.5; white-space:pre-wrap; word-break:break-word;">${value}</div>
                                    ${divider}
                                </div>
                            `;
                        });
                        card.innerHTML = innerHTML;
                        dom.appendChild(card);
                    });

                    // --- 3. 创建主下载按钮 ---
                    const btn = document.createElement("button");
                    btn.innerHTML = "📸";
                    btn.title = "Export Options";
                    btn.style.cssText = `
                        position: absolute; top: 15px; right: 15px;
                        width: 36px; height: 36px;
                        display: flex; align-items: center; justify-content: center;
                        background: rgba(255, 255, 255, 0.15);
                        color: white; border: 1px solid rgba(255, 255, 255, 0.1);
                        border-radius: 50%; font-size: 16px; cursor: pointer;
                        z-index: 101; backdrop-filter: blur(4px);
                        transition: all 0.2s ease;
                    `;
                    
                    // --- 4. 创建高级导出菜单 ---
                    const optionsMenu = document.createElement("div");
                    optionsMenu.style.cssText = `
                        position: absolute; top: 60px; right: 15px;
                        display: none; flex-direction: column; gap: 6px;
                        background: rgba(20, 20, 20, 0.95); padding: 8px;
                        border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.15);
                        z-index: 100; backdrop-filter: blur(8px);
                        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
                        min-width: 120px;
                    `;

                    const captureImageBlob = async (scaleRatio) => {
                        optionsMenu.style.display = "none";
                        btn.style.display = "none";
                        try {
                            const htmlToImage = await loadHtmlToImage();
                            const blob = await htmlToImage.toBlob(dom, {
                                backgroundColor: "#111",
                                pixelRatio: scaleRatio,
                                style: { transform: 'none', maxHeight: 'none', height: 'auto' }
                            });
                            return blob;
                        } catch (err) {
                            console.error("Capture failed:", err);
                            alert("截图生成失败，请查看控制台");
                            return null;
                        } finally {
                            btn.style.display = "flex";
                        }
                    };

                    const scales = [
                        { label: "300%", ratio: 3 },
                        { label: "400%", ratio: 4 },
                        { label: "500%", ratio: 5 },
                        { label: "800%", ratio: 8 }
                    ];

                    scales.forEach(scale => {
                        const row = document.createElement("div");
                        row.style.cssText = `display: flex; gap: 4px; width: 100%;`;

                        const dlBtn = document.createElement("button");
                        dlBtn.innerText = scale.label;
                        dlBtn.title = `Download at ${scale.label}`;
                        dlBtn.style.cssText = `
                            flex: 1; background: rgba(255, 255, 255, 0.05); color: #ddd;
                            border: none; padding: 6px 10px; border-radius: 4px;
                            cursor: pointer; font-size: 11px; text-align: center;
                            transition: background 0.2s;
                        `;
                        
                        const cpBtn = document.createElement("button");
                        cpBtn.innerText = "📋";
                        cpBtn.title = "Copy to Clipboard";
                        cpBtn.style.cssText = `
                            flex: 0 0 auto; background: rgba(255, 255, 255, 0.05); color: #ddd;
                            border: none; padding: 6px 8px; border-radius: 4px;
                            cursor: pointer; font-size: 12px; transition: background 0.2s;
                        `;

                        const addHover = (el) => {
                            el.onmouseenter = () => { el.style.background = "rgba(0, 120, 255, 0.6)"; el.style.color = "#fff"; };
                            el.onmouseleave = () => { el.style.background = "rgba(255, 255, 255, 0.05)"; el.style.color = "#ddd"; };
                        };
                        addHover(dlBtn);
                        addHover(cpBtn);

                        dlBtn.onclick = async (e) => {
                            e.stopPropagation();
                            const blob = await captureImageBlob(scale.ratio);
                            if (blob) {
                                const url = URL.createObjectURL(blob);
                                const link = document.createElement("a");
                                link.href = url;
                                link.download = `JSON_Export_${scale.ratio}x_${Date.now()}.png`;
                                document.body.appendChild(link);
                                link.click();
                                document.body.removeChild(link);
                                URL.revokeObjectURL(url);
                            }
                        };

                        cpBtn.onclick = async (e) => {
                            e.stopPropagation();
                            const blob = await captureImageBlob(scale.ratio);
                            if (blob) {
                                try {
                                    await navigator.clipboard.write([new ClipboardItem({[blob.type]: blob})]);
                                    const originalText = cpBtn.innerText;
                                    cpBtn.innerText = "✅";
                                    setTimeout(() => cpBtn.innerText = originalText, 1500);
                                } catch (err) {
                                    console.error("Clipboard error:", err);
                                    alert("复制失败：需 HTTPS 或 Localhost 环境");
                                }
                            }
                        };

                        row.appendChild(dlBtn);
                        row.appendChild(cpBtn);
                        optionsMenu.appendChild(row);
                    });

                    btn.onmouseenter = () => { btn.style.background = "rgba(255, 255, 255, 0.4)"; btn.style.transform = "scale(1.1)"; };
                    btn.onmouseleave = () => { btn.style.background = "rgba(255, 255, 255, 0.15)"; btn.style.transform = "scale(1.0)"; };
                    btn.onclick = (e) => {
                        e.stopPropagation();
                        const isVisible = optionsMenu.style.display === "flex";
                        optionsMenu.style.display = isVisible ? "none" : "flex";
                    };
                    dom.onclick = () => { optionsMenu.style.display = "none"; };

                    dom.appendChild(btn);
                    dom.appendChild(optionsMenu);

                    // --- 5. 尺寸调整逻辑 ---
                    setTimeout(() => {
                        let shouldForceResize = false;
                        
                        const currentWidth = this.size[0];
                        const minTwoColumnsWidth = (unitWidth * 2) + gap + padding;
                        if (currentWidth < minTwoColumnsWidth) {
                            shouldForceResize = true;
                        }

                        if (this._prevColumns !== paramColumns) {
                            shouldForceResize = true;
                            this._prevColumns = paramColumns; 
                        }

                        if (shouldForceResize) {
                            // 使用 effectiveColumns 确保少于指定列数时铺满宽度
                            const targetTableWidth = (effectiveColumns * unitWidth) + ((Math.max(0, effectiveColumns - 1)) * gap) + padding;
                            const targetNodeWidth = targetTableWidth + 60; 
                            this.size[0] = Math.max(320, targetNodeWidth);
                        }

                        this.setDirtyCanvas(true, true);

                        // 高度缓冲调整
                        requestAnimationFrame(() => {
                            const realScrollHeight = dom.scrollHeight;
                            // 将缓冲高度从 250 减少到 120 (约半个单元格高度)
                            const bufferHeight = 120; 
                            this.size[1] = Math.max(200, realScrollHeight + bufferHeight);
                            
                            this.setDirtyCanvas(true, true);
                        });

                    }, 50); 
                }
            };
        }
    },
});