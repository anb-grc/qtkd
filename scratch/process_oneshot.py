# -*- coding: utf-8 -*-
"""
Script xử lý một chạm: Chuẩn hóa và nạp dữ liệu 4 môn TVU vào LearnIZ:
1. GDTC 1: 206 câu
2. KTVM: 152 câu
3. TCTT: 183 câu
4. THUD: 176 câu
"""
import os
import json

BASE_DIR = '_sources/TVU/Quan_tri_kinh_doanh_DH'

FOLDER_MAP = {
    'GDTC1': '13. GIÁO DỤC THỂ CHẤT 1',
    'KTVM': '14. KINH TẾ VĨ MÔ',
    'TCTT': '15. TÀI CHÍNH TIỀN TỆ',
    'THUD': '16. TIN HỌC ỨNG DỤNG CƠ BẢN'
}

EXPECTED_COUNTS = {
    'GDTC1': 206,
    'KTVM': 152,
    'TCTT': 183,
    'THUD': 176
}

def normalize_item(item):
    # Đảm bảo đủ 5 keys chuẩn
    # 1. weight: chỉ nhận 'high' hoặc 'normal'
    weight = item.get('weight')
    if weight != 'high':
        weight = 'normal'
        
    question = item.get('question', '').strip()
    answer = item.get('answer', '').strip()
    options = item.get('options', [])
    tags = item.get('tags', [])
    
    # Chuẩn hóa tags: loại bỏ None, strip khoảng trắng
    tags = [t.strip() for t in tags if t and isinstance(t, str)]
    if not tags:
        tags = ["Kiến thức", "Nền tảng"]
        
    return {
        "tags": tags,
        "question": question,
        "options": options,
        "answer": answer,
        "weight": weight
    }

def run_process():
    results = {}
    
    for code, folder_name in FOLDER_MAP.items():
        folder_path = os.path.join(BASE_DIR, folder_name)
        qs_file = os.path.join(folder_path, 'qs.json')
        staging_dir = os.path.join(folder_path, 'staging')
        os.makedirs(staging_dir, exist_ok=True)
        temp_qs_file = os.path.join(staging_dir, 'temp_qs.json')
        
        if not os.path.exists(qs_file):
            print(f"[{code}] LỖI: Không tìm thấy {qs_file}")
            continue
            
        with open(qs_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        print(f"[{code}] Đang chuẩn hóa {len(data)} câu...")
        
        normalized_data = []
        high_count = 0
        normal_count = 0
        
        for idx, item in enumerate(data):
            norm_item = normalize_item(item)
            if norm_item['weight'] == 'high':
                high_count += 1
            else:
                normal_count += 1
            normalized_data.append(norm_item)
            
        # Kiểm tra số lượng
        expected = EXPECTED_COUNTS[code]
        actual = len(normalized_data)
        if actual != expected:
            raise ValueError(f"[{code}] Lệch số lượng câu: kỳ vọng {expected}, thực tế {actual}")
            
        # 1. Ghi vào staging
        with open(temp_qs_file, 'w', encoding='utf-8') as f:
            json.dump(normalized_data, f, ensure_ascii=False, indent=2)
            
        # 2. Validate staging file
        with open(temp_qs_file, 'r', encoding='utf-8') as f:
            check_data = json.load(f)
            assert len(check_data) == expected
            for item in check_data:
                assert set(item.keys()) == {'tags', 'question', 'options', 'answer', 'weight'}
                assert item['weight'] in ('high', 'normal')
                assert len(item['options']) == 4
                assert len(item['question']) > 0
                assert len(item['answer']) > 0
                
        # 3. Ghi đè vào qs.json chính
        with open(qs_file, 'w', encoding='utf-8') as f:
            json.dump(normalized_data, f, ensure_ascii=False, indent=2)
            
        results[code] = {
            'total': actual,
            'high': high_count,
            'normal': normal_count,
            'status': 'OK'
        }
        print(f"[{code}] Hoàn tất: {actual} câu (High: {high_count}, Normal: {normal_count})")
        
    print("\n=== KẾT QUẢ TỔNG HỢP ===")
    print(json.dumps(results, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    run_process()
