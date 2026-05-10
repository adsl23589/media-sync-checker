import os
import csv
import datetime

# ================= 基礎設定 =================
# 取得今日日期與當前資料夾路徑
date_str = datetime.datetime.now().strftime("%y%m%d")
current_dir = os.path.dirname(os.path.abspath(__file__))

# 輸出的 CSV 檔案路徑
OUTPUT_FILE = os.path.join(current_dir, f'drive_media_list_{date_str}.csv')

# 要掃描的媒體副檔名清單
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.3gp', '.wmv', '.flv'}
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.heic', '.bmp', '.gif', '.webp'}
# ==========================================

def generate_drive_media_list():
    print("====================================")
    print("歡迎使用「雲端硬碟媒體清單」產生器")
    print("====================================")
    
    target_folder = input("👉 請貼上你要掃描的 Google 雲端硬碟資料夾路徑：\n").strip().strip('\"').strip('\'')
    
    print(f"\n準備掃描: {target_folder}")
    print("掃描中，這可能需要一點時間，請稍候...\n")
    
    if not os.path.exists(target_folder):
        print("❌ 錯誤：找不到這個資料夾。")
        input("按 Enter 鍵結束程式...")
        return

    media_count = 0

    try:
        with open(OUTPUT_FILE, mode='w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(["檔案類型", "檔名", "副檔名", "大小(MB)", "完整路徑"])
            
            for root, dirs, files in os.walk(target_folder):
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    media_type = ""
                    
                    if ext in VIDEO_EXTS:
                        media_type = "影片"
                    elif ext in IMAGE_EXTS:
                        media_type = "圖片"
                    
                    if media_type:
                        file_path = os.path.join(root, file)
                        try:
                            size_bytes = os.path.getsize(file_path)
                            size_mb = round(size_bytes / (1024 * 1024), 2)
                            
                            writer.writerow([media_type, file, ext, size_mb, file_path])
                            media_count += 1
                        except Exception as e:
                            print(f"⚠️ 無法讀取檔案 {file}: {e}")
                            
        print(f"✅ 大功告成！共找到 {media_count} 個媒體檔案。")
        print(f"📁 清單已儲存至: {OUTPUT_FILE}")
        
    except PermissionError:
        print("❌ 錯誤：沒有權限寫入檔案。")
    except Exception as e:
        print(f"❌ 發生未知的錯誤: {e}")
        
    input("\n按 Enter 鍵結束程式...")

if __name__ == '__main__':
    generate_drive_media_list()