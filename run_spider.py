from DrissionPage import ChromiumPage
import pandas as pd
import time


def scrape_test_50():
    target = 99999  # 自动检测数据末尾
    
    print("🚀 启动...")
    page = ChromiumPage()
    page.listen.start('queryListByPage')
    
    # 移动端URL - 滚动加载
    page.get('https://vocational.smartedu.cn/mobilenew/#/pages/home2/index?tabIndex=1')
    time.sleep(3)
    
    all_data = []
    seen_ids = set()
    
    print(f"🎯 目标: {target} 条，滚动加载中...")
    
    no_new_count = 0  # 连续无新数据计数
    last_count = 0
    
    # 滚动加载（1600条大约需要180次滚动）
    for i in range(200):
        page.scroll.to_bottom()
        time.sleep(1.5)
        
        # 实时处理数据包
        pkt = page.listen.wait(timeout=2)
        if pkt:
            try:
                data = pkt.response.body
                if 'content' in data and 'list' in data['content']:
                    for item in data['content']['list']:
                        name = item.get('mc') or item.get('title')
                        if not name:
                            continue
                        uid = item.get('id') or name
                        if uid in seen_ids:
                            continue
                        seen_ids.add(uid)
                        
                        all_data.append({
                            "课程名称": name,
                            "学校名称": item.get('xxmc') or "",
                            "专业/标签": ",".join(filter(None, [item.get('zy'), item.get('hy'), item.get('cy')])),
                            "来源平台": item.get('ly') or "智慧职教"
                        })
            except:
                pass
        
        print(f"⬇️ 滚动{i+1}: 累计 {len(all_data)} 条")
        
        # 检测是否有新数据（至少100条后才检测）
        if len(all_data) > 100 and len(all_data) == last_count:
            no_new_count += 1
            if no_new_count >= 8:  # 连续8次无新数据，停止
                print("📊 已到达数据末尾，停止滚动")
                break
        else:
            no_new_count = 0
        last_count = len(all_data)
        
        if len(all_data) >= target:
            break
    
    # 保存
    if all_data:
        df = pd.DataFrame(all_data[:target])
        df.to_excel("智慧职教_全部数据.xlsx", index=False)
        print(f"\n🎉 共 {len(df)} 条 → 智慧职教_全部数据.xlsx")
        print("\n前10条:")
        print(df.head(10))
    else:
        print("❌ 无数据")


if __name__ == "__main__":
    scrape_test_50()