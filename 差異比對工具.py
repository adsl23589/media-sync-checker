import os
import csv
import glob
import datetime
from collections import defaultdict

# ================= 基礎設定 =================
current_dir = os.path.dirname(os.path.abspath(__file__))
date_str = datetime.datetime.now().strftime("%y%m%d")
OUTPUT_CSV = os.path.join(current_dir, f'media_comparison_report_{date_str}.csv')

# 統一設定最嚴格的大小誤差容忍度 (0.01 MB)
SIZE_TOLERANCE = 0.01
# ==========================================

def get_category_from_path(path):
    normalized_path = path.replace('\\', '/')
    parts = normalized_path.strip('/').split('/')
    if len(parts) >= 2:
        return parts[-2] 
    return "未分類"

def find_latest_file(pattern):
    """
    透過檔名模式尋找檔案，若有多個則依字母遞減排序取第一筆 (即最新日期)
    """
    files = glob.glob(os.path.join(current_dir, pattern))
    if not files:
        return None
    files.sort(reverse=True)
    return files[0]

def compare_media_lists():
    print("====================================")
    print("開始比對手機與雲端的媒體清單 (圖片與影片)")
    print("====================================\n")

    # 1. 自動尋找符合命名規範且最新日期的檔案
    phone_csv = find_latest_file('phone_media_list_*.csv')
    drive_csv = find_latest_file('drive_media_list_*.csv')

    if not phone_csv:
        print(f"❌ 錯誤：找不到手機清單！\n請確認資料夾內有類似 'phone_media_list_[日期].csv' 的檔案。")
        input("\n按 Enter 鍵結束程式...")
        return
    if not drive_csv:
        print(f"❌ 錯誤：找不到雲端清單！\n請確認資料夾內有類似 'drive_media_list_[日期].csv' 的檔案。")
        input("\n按 Enter 鍵結束程式...")
        return

    print(f"讀取手機清單：{os.path.basename(phone_csv)}")
    print(f"讀取雲端清單：{os.path.basename(drive_csv)}\n")

    # 字典結構：[分類][檔名] = {'type': 類型, 'm_exist': 布林, 'c_exist': 布林, 'm_size': 數值, 'c_size': 數值}
    file_tracker = defaultdict(lambda: defaultdict(lambda: {'type': '未知', 'm_exist': False, 'c_exist': False, 'm_size': 0.0, 'c_size': 0.0}))

    # 2. 寫入手機資料
    with open(phone_csv, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            filename = row.get("檔名")
            fullpath = row.get("完整路徑")
            media_type = row.get("檔案類型", "未知")
            size_str = row.get("大小(MB)", "0")
            
            if filename and fullpath:
                category = get_category_from_path(fullpath)
                file_tracker[category][filename]['m_exist'] = True
                file_tracker[category][filename]['type'] = media_type
                try:
                    file_tracker[category][filename]['m_size'] = float(size_str)
                except ValueError:
                    pass

    # 3. 寫入雲端資料
    with open(drive_csv, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            filename = row.get("檔名")
            fullpath = row.get("完整路徑")
            media_type = row.get("檔案類型", "未知")
            size_str = row.get("大小(MB)", "0")
            
            if filename and fullpath:
                category = get_category_from_path(fullpath)
                file_tracker[category][filename]['c_exist'] = True
                file_tracker[category][filename]['type'] = media_type # 以防雲端有而手機無
                try:
                    file_tracker[category][filename]['c_size'] = float(size_str)
                except ValueError:
                    pass

    # 4. 分析差異
    print("分析差異並產生報表中...")
    diff_results = []
    
    for category, files in file_tracker.items():
        for filename, data in files.items():
            m_exist = data['m_exist']
            c_exist = data['c_exist']
            m_size = data['m_size']
            c_size = data['c_size']
            media_type = data['type']
            
            if m_exist and not c_exist:
                diff_results.append([media_type, category, filename, "僅存在於手機 (雲端缺檔)", m_size, "無", "無法比較"])
            elif c_exist and not m_exist:
                diff_results.append([media_type, category, filename, "僅存在於雲端 (手機無此檔)", "無", c_size, "無法比較"])
            elif m_exist and c_exist:
                diff = round(m_size - c_size, 2)
                # 判斷是否大於 0.01 MB 的容忍度
                if diff > SIZE_TOLERANCE:
                    diff_results.append([media_type, category, filename, "手機檔案較大 (雲端可能被壓縮)", m_size, c_size, diff])
                elif diff < -SIZE_TOLERANCE:
                    diff_results.append([media_type, category, filename, "雲端檔案較大", m_size, c_size, diff])

    # 5. 輸出報表
    try:
        if not diff_results:
            print("\n🎉 太完美了！手機和雲端的所有圖片與影片數量及大小完全一致！")
        else:
            with open(OUTPUT_CSV, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(["檔案類型", "分類", "檔名", "存在狀態", "手機大小(MB)", "雲端大小(MB)", "大小差異(MB)"])
                
                # 排序權重：1.檔案類型 2.存在狀態 3.分類 4.檔名
                diff_results.sort(key=lambda x: (x[0], x[3], x[1], x[2]))
                writer.writerows(diff_results)
                
            print(f"\n✅ 比對大功告成！共找出 {len(diff_results)} 個差異檔案。")
            print(f"📁 報表已儲存至：{OUTPUT_CSV}")
            
    except PermissionError:
        print(f"\n❌ 錯誤：沒有權限寫入檔案。請確認報表是否已經被 Calc 開啟了。")
    except Exception as e:
        print(f"\n❌ 發生未知的錯誤: {e}")

    input("\n按 Enter 鍵結束程式...")

if __name__ == '__main__':
    compare_media_lists()