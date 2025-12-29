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
    name: "AI-Video.StoryboardGridPreview",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "StoryboardGridPreview") {
            
            const onExecuted = nodeType.prototype.onExecuted;
            nodeType.prototype.onExecuted = function (message) {
                onExecuted?.apply(this, arguments);

                let container = this.widgets?.find(w => w.name === "grid_container");
                if (!container) {
                    const el = document.createElement("div");
                    el.style.cssText = `
                        position: relative;
                        display: grid;
                        gap: 12px;
                        padding: 12px;
                        background: #111;
                        border-radius: 8px;
                        border: 1px solid #333;
                        height: auto;
                        overflow: hidden; 
                    `;
                    container = this.addDOMWidget("grid_container", "HTML", el);
                }

                const dom = container.element;
                dom.innerHTML = ""; 

                if (message?.grid_data) {
                    // 1. 获取用户设置的列数
                    const userSetColumns = Array.isArray(message.columns) ? message.columns[0] : (message.columns || 4);
                    
                    // 2. 获取实际数据量
                    const itemCount = message.grid_data.length;

                    // 3. 自适应计算列数
                    const columns = (itemCount > 0 && itemCount < userSetColumns) ? itemCount : userSetColumns;

                    const unitWidth = 260; 
                    const gap = 12;
                    const padding = 24;

                    dom.style.gridTemplateColumns = `repeat(auto-fill, minmax(${unitWidth}px, 1fr))`;

                    const refreshNodeSize = () => {
                        // 使用计算后的 columns 来决定节点的总宽度
                        const targetWidth = (columns * unitWidth) + ((columns - 1) * gap) + padding + (unitWidth * 0.5);
                        
                        // --- 高度计算逻辑修改 ---
                        // 修改为: 真实内容高度 + 单元格高度的一半 (约 130px)
                        // 这样可以保证底部有足够的 breathing room
                        const contentHeight = dom.scrollHeight + (unitWidth * 0.5); 
                        
                        this.size = [targetWidth, Math.max(300, contentHeight)];
                        this.setDirtyCanvas(true, true);
                    };

                    message.grid_data.forEach(item => {
                        const cell = document.createElement("div");
                        cell.style.cssText = `
                            display: flex; flex-direction: column;
                            background: #222; border-radius: 4px;
                            border: 1px solid #444; overflow: hidden; height: auto;
                            min-width: ${unitWidth}px;
                        `;
                        cell.innerHTML = `
                            <div style="width:100%; display:flex; background:#000; align-items:center; justify-content:center; position:relative;">
                                <img class="preview-img" src="${item.url}" style="width:100%; height:auto; display:block; object-fit:contain;">
                                <span style="position:absolute; top:4px; left:4px; background:rgba(0,120,255,0.8); padding:1px 4px; border-radius:2px; color:#fff; font-size:9px; font-weight:bold;">#${item.id}</span>
                            </div>
                            <div style="padding:10px; display:flex; flex-direction:column; gap:8px; flex:1;">
                                <div style="color:#00ff88; font-weight:bold; font-size:11px;">[${item.framing}]</div>
                                <div style="color:#efefef; font-size:10.5px; line-height:1.4; white-space:normal; word-break:break-word;">${item.content}</div>
                                
                                <div style="margin-top:auto; padding-top:8px; border-top:1px solid #333; display:flex; flex-direction:column; gap:4px; font-size:9px; color:#999;">
                                    <div style="color:#bbb; white-space:normal; word-break:break-word; line-height:1.3; padding-bottom: 4px; border-bottom: 1px dashed #333;">
                                        Audio: ${item.audio}
                                    </div>
                                    <div style="text-align:right; color:#666; padding-top: 2px;">
                                        Duration: ${item.duration}s
                                    </div>
                                </div>
                            </div>
                        `;
                        const img = cell.querySelector('.preview-img');
                        img.onload = () => refreshNodeSize();
                        dom.appendChild(cell);
                    });

                    // --- 1. 创建主下载按钮 ---
                    const btn = document.createElement("button");
                    btn.innerHTML = "📸";
                    btn.title = "Export Image Options";
                    btn.style.cssText = `
                        position: absolute;
                        top: 15px; 
                        right: 15px;
                        width: 36px;
                        height: 36px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        background: rgba(255, 255, 255, 0.15);
                        color: white;
                        border: 1px solid rgba(255, 255, 255, 0.1);
                        border-radius: 50%;
                        font-size: 16px;
                        cursor: pointer;
                        transition: all 0.2s ease;
                        z-index: 101;
                        backdrop-filter: blur(4px);
                    `;
                    
                    // --- 2. 创建倍率选择菜单 (默认隐藏) ---
                    const optionsMenu = document.createElement("div");
                    optionsMenu.style.cssText = `
                        position: absolute;
                        top: 60px;
                        right: 15px;
                        display: none;
                        flex-direction: column;
                        gap: 6px;
                        background: rgba(20, 20, 20, 0.95);
                        padding: 8px;
                        border-radius: 8px;
                        border: 1px solid rgba(255, 255, 255, 0.15);
                        z-index: 100;
                        backdrop-filter: blur(8px);
                        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
                        min-width: 120px;
                    `;

                    // 定义通用处理函数：截图并返回 Blob
                    const captureImageBlob = async (scaleRatio) => {
                        optionsMenu.style.display = "none";
                        btn.style.display = "none";
                        
                        try {
                            const htmlToImage = await loadHtmlToImage();
                            const blob = await htmlToImage.toBlob(dom, {
                                backgroundColor: "#111",
                                pixelRatio: scaleRatio,
                                style: {
                                    transform: 'none', 
                                    maxHeight: 'none', 
                                    height: 'auto'
                                }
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
                        row.style.cssText = `
                            display: flex;
                            gap: 4px;
                            width: 100%;
                        `;

                        const dlBtn = document.createElement("button");
                        dlBtn.innerText = scale.label;
                        dlBtn.title = `Download at ${scale.label}`;
                        dlBtn.style.cssText = `
                            flex: 1;
                            background: rgba(255, 255, 255, 0.05);
                            color: #ddd;
                            border: none;
                            padding: 6px 10px;
                            border-radius: 4px;
                            cursor: pointer;
                            font-size: 11px;
                            text-align: center;
                            transition: background 0.2s;
                        `;
                        
                        const cpBtn = document.createElement("button");
                        cpBtn.innerText = "📋";
                        cpBtn.title = "Copy to Clipboard";
                        cpBtn.style.cssText = `
                            flex: 0 0 auto;
                            background: rgba(255, 255, 255, 0.05);
                            color: #ddd;
                            border: none;
                            padding: 6px 8px;
                            border-radius: 4px;
                            cursor: pointer;
                            font-size: 12px;
                            transition: background 0.2s;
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
                                link.download = `storyboard_${scale.ratio}x_${Date.now()}.png`;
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
                                    await navigator.clipboard.write([
                                        new ClipboardItem({
                                            [blob.type]: blob
                                        })
                                    ]);
                                    const originalText = cpBtn.innerText;
                                    cpBtn.innerText = "✅";
                                    setTimeout(() => cpBtn.innerText = originalText, 1500);
                                } catch (err) {
                                    console.error("Clipboard write failed:", err);
                                    alert("复制失败：需 HTTPS 或 localhost 环境");
                                }
                            }
                        };

                        row.appendChild(dlBtn);
                        row.appendChild(cpBtn);
                        optionsMenu.appendChild(row);
                    });

                    btn.onmouseenter = () => { 
                        btn.style.background = "rgba(255, 255, 255, 0.4)"; 
                        btn.style.transform = "scale(1.1)";
                    };
                    btn.onmouseleave = () => { 
                        btn.style.background = "rgba(255, 255, 255, 0.15)"; 
                        btn.style.transform = "scale(1.0)";
                    };
                    
                    btn.onclick = (e) => {
                        e.stopPropagation();
                        const isVisible = optionsMenu.style.display === "flex";
                        optionsMenu.style.display = isVisible ? "none" : "flex";
                    };
                    
                    dom.onclick = () => { optionsMenu.style.display = "none"; };

                    dom.appendChild(btn);
                    dom.appendChild(optionsMenu);

                    setTimeout(refreshNodeSize, 200);
                }
            };
        }
    },
});