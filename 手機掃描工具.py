import os
import csv
import datetime

# ================= 基礎設定 =================
# 自動取得今天的日期，格式為 yyMMdd (例如：260510)
date_str = datetime.datetime.now().strftime("%y%m%d")

# 輸出的 CSV 檔案路徑 (存在內部儲存空間最外層)
OUTPUT_FILE = f'/storage/emulated/0/phone_media_list_{date_str}.csv'

# 要掃描的媒體副檔名清單
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.3gp', '.wmv', '.flv'}
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.heic', '.bmp', '.gif', '.webp'}
# ==========================================

def choose_folder():
    base = '/storage/emulated/0'
    print("====================================")
    print("請選擇你要掃描的媒體位置 (輸入數字並按 Enter)：")
    print("1. 📷 手機相機拍的影片與照片 (Camera)")
    print("2. 💬 LINE 或其他相簿 (Pictures)")
    print("3. 📥 網路下載 (Download)")
    print("4. 📱 掃描整支手機 (最完整，會連所有資料夾一起找)")
    print("====================================")
    
    choice = input("👉 請輸入數字 (1-4): ").strip()
    
    if choice == '1': return os.path.join(base, 'DCIM', 'Camera')
    elif choice == '2': return os.path.join(base, 'Pictures')
    elif choice == '3': return os.path.join(base, 'Download')
    elif choice == '4': return base
    else:
        print("⚠️ 選擇無效，將預設為「手機相機」。")
        return os.path.join(base, 'DCIM', 'Camera')

def generate_phone_media_list():
    TARGET_FOLDER = choose_folder()
    print(f"\n準備掃描: {TARGET_FOLDER}")
    print("掃描中，請稍候...\n")
    
    if not os.path.exists(TARGET_FOLDER):
        print("❌ 錯誤：找不到這個資料夾。")
        print("可能手機裡沒有這個資料夾，或是 Pydroid 3 沒有「存取所有檔案」的權限。")
        return

    media_count = 0

    try:
        with open(OUTPUT_FILE, mode='w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(["檔案類型", "檔名", "副檔名", "大小(MB)", "完整路徑"])
            
            for root, dirs, files in os.walk(TARGET_FOLDER):
                # 自動略過 Android 系統隱藏的資料夾，避免報錯
                if '/Android/data' in root or '/Android/obb' in root or '/.Trash' in root:
                    continue
                    
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    media_type = ""
                    
                    if ext in VIDEO_EXTS:
                        media_type = "影片"
                    elif ext in IMAGE_EXTS:
                        media_type = "圖片"
                    
                    # 只有符合清單的類型才紀錄
                    if media_type:
                        file_path = os.path.join(root, file)
                        try:
                            # 取大小並四捨五入至小數點後兩位 (0.01MB)
                            size_bytes = os.path.getsize(file_path)
                            size_mb = round(size_bytes / (1024 * 1024), 2)
                            
                            writer.writerow([media_type, file, ext, size_mb, file_path])
                            media_count += 1
                        except Exception:
                            pass
                            
        print(f"✅ 大功告成！共找到 {media_count} 個媒體檔案。")
        print(f"📁 清單已儲存至: {OUTPUT_FILE}")

    except PermissionError:
        print("❌ 錯誤：沒有權限寫入檔案。請至手機設定允許 Pydroid 3「存取所有檔案」。")
    except Exception as e:
        print(f"❌ 發生未知的錯誤: {e}")

if __name__ == '__main__':
    generate_phone_media_list()