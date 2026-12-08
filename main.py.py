import os
import time
from bs4 import BeautifulSoup
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def run_sppu_fast_scraper():
    input_csv = "extracted_prns.csv"  # input file for seat no./PRN NO.
    output_csv = "master_reval_results.csv"  # output file containing all infomartion

    if not os.path.exists(input_csv):
        print(f"[!] '{input_csv}' file not found.")
        return

    print("=" * 50)
    print(" SPPU Revaluation Results  Scraper ")
    print("=" * 50)
    search_choice = (
        input(
            "Are your input items 'Seat No' or 'PRN No'?\nType exactly [Seat No"
            " / PRN No]: "
        )
        .strip()
        .title()
    )

    if search_choice not in ["Seat No", "Prn No"]:
        print(
            "[!] Invalid choice! Defaulting to 'PRN No'. (Tip: Type exactly 'Seat"
            " No' or 'PRN No')"
        )
        search_type = "PRN No"
    else:
        search_type = "PRN No" if search_choice == "Prn No" else search_choice

    print(f"[*] Mode Selected: Searching by -> {search_type}")

    df_input = pd.read_csv(input_csv)
    file_exists = os.path.exists(output_csv)

    print("[*] Opening Chrome browser...")
    driver = webdriver.Chrome()
    driver.get("https://pun.unipune.ac.in/revalresult/")

    print("\n" + "=" * 60)
    print(
        "[!] BROWSER OPENED!"
        "\n1. Select your exam on the webpage."
        "\n2. Once the search form appears on screen, come back here and"
        "\n   **PRESS ENTER** in the terminal!"
    )
    print("=" * 60 + "\n")

    input("Press Enter here AFTER reaching the search form page...")

    wait = WebDriverWait(driver, 10)

    # Lock the search type dropdown once per session
    try:
        search_by_elem = wait.until(
            EC.presence_of_element_located((By.NAME, "cboSearchBy"))
        )
        sel = Select(search_by_elem)
        sel.select_by_value(search_type)
        print(f"[*] Dropdown successfully locked to: {search_type}")
    except Exception as e:
        print(f"[!] Failed to set search type dropdown: {e}")
        driver.quit()
        return

    all_records = []

    for index, row in df_input.iterrows():
        item_val = str(row.iloc[0]).strip()
        print(
            f"\n[*] Processing {search_type} ({index + 1}/{len(df_input)}):"
            f" {item_val}"
        )

        try:
            if "ShowSubjectList.aspx" in driver.current_url:
                print("[!] Detected redirect. Recovering back to search form...")
                driver.back()
                time.sleep(1)

            search_box = wait.until(
                EC.presence_of_element_located((By.NAME, "txtSearch"))
            )
            search_box.clear()
            search_box.send_keys(item_val)

            submit_btn = driver.find_element(By.NAME, "btnShow")
            submit_btn.click()

            time.sleep(1.2)

            if "ShowSubjectList.aspx" in driver.current_url:
                print(
                    f"[!] Session redirected for {item_val} (No data / Invalid). Skipping."
                )
                driver.back()
                time.sleep(1)
                continue

            soup = BeautifulSoup(driver.page_source, "html.parser")

            marks_table = soup.find("table", {"id": "grdMarksheet"})
            college_table = soup.find("table", {"id": "grdColleges"})

            # Extract student details using exact ASP.NET IDs from source HTML
            def extract_metadata(soup_obj, searched_val, s_type):
                seat_elem = soup_obj.find("span", {"id": "txtseatno"})
                name_elem = soup_obj.find("span", {"id": "txtName"})
                prn_elem = soup_obj.find("span", {"id": "txtPRNNO"})

                seat_no = (
                    seat_elem.get_text(strip=True)
                    if seat_elem
                    else (searched_val if s_type == "Seat No" else "")
                )
                name = name_elem.get_text(strip=True) if name_elem else ""
                prn = (
                    prn_elem.get_text(strip=True)
                    if prn_elem
                    else (searched_val if s_type == "PRN No" else "")
                )
                return seat_no, prn, name

            if marks_table:
                seat_no, prn, name = extract_metadata(soup, item_val, search_type)
                rows = marks_table.find_all("tr")[1:]
                for r in rows:
                    cols = r.find_all("td")
                    if len(cols) >= 5:
                        record = {
                            "Seat No.": seat_no,
                            "PRN": prn,
                            "Name": name,
                            "SubCode": cols[0].get_text(strip=True),
                            "SubName": cols[1].get_text(strip=True),
                            "Obt": cols[2].get_text(strip=True),
                            "CHng": cols[3].get_text(strip=True),
                            "Remarks": cols[4].get_text(strip=True),
                        }
                        all_records.append(record)
                print(
                    f"[+] Extracted directly for {item_val} | Name: {name} | Seat:"
                    f" {seat_no}"
                )

                try:
                    back_btn = driver.find_element(By.ID, "lnExit")
                    back_btn.click()
                    time.sleep(0.8)
                except:
                    pass

            elif college_table:
                result_link = driver.find_elements(
                    By.XPATH, "//a[contains(text(), 'Result')]"
                )
                if result_link:
                    result_link[0].click()
                    time.sleep(1.2)

                    marks_soup = BeautifulSoup(driver.page_source, "html.parser")
                    seat_no, prn, name = extract_metadata(
                        marks_soup, item_val, search_type
                    )
                    marks_table2 = marks_soup.find("table", {"id": "grdMarksheet"})

                    if marks_table2:
                        rows = marks_table2.find_all("tr")[1:]
                        for r in rows:
                            cols = r.find_all("td")
                            if len(cols) >= 5:
                                record = {
                                    "Seat No.": seat_no,
                                    "PRN": prn,
                                    "Name": name,
                                    "SubCode": cols[0].get_text(strip=True),
                                    "SubName": cols[1].get_text(strip=True),
                                    "Obt": cols[2].get_text(strip=True),
                                    "CHng": cols[3].get_text(strip=True),
                                    "Remarks": cols[4].get_text(strip=True),
                                }
                                all_records.append(record)
                        print(
                            f"[+] Extracted via grid for {item_val} | Name: {name} | Seat:"
                            f" {seat_no}"
                        )

                    try:
                        back_btn = driver.find_element(By.ID, "lnExit")
                        back_btn.click()
                        time.sleep(0.8)
                    except:
                        try:
                            back_btn2 = driver.find_element(By.ID, "lnBack")
                            back_btn2.click()
                            time.sleep(0.8)
                        except:
                            pass
                else:
                    print(f"[!] Result link not found in grid for {item_val}")

            else:
                print(
                    f"[!] No record or table found for {search_type}: {item_val}"
                    " (Invalid / No Data)."
                )
                try:
                    back_btn = driver.find_element(By.ID, "lnBack")
                    back_btn.click()
                    time.sleep(0.8)
                except:
                    pass

        except Exception as e:
            print(f"[!] Error processing {search_type} {item_val}: {e}")
            try:
                if "ShowSubjectList.aspx" in driver.current_url:
                    driver.back()
                    time.sleep(1.5)
            except:
                pass

    # Save compiled data to Master CSV with exact requested columns
    if all_records:
        df_out = pd.DataFrame(all_records)
        column_order = [
            "Seat No.",
            "PRN",
            "Name",
            "SubCode",
            "SubName",
            "Obt",
            "CHng",
            "Remarks",
        ]
        df_out = df_out[column_order]
        df_out.to_csv(output_csv, mode="a", index=False, header=not file_exists)
        print(
            f"\n[+] Success! All data successfully saved to '{output_csv}' in exact"
            " requested format."
        )
    else:
        print("\n[!] No records could be extracted.")

    print("[*] Closing browser...")
    time.sleep(2)
    driver.quit()


if __name__ == "__main__":
    run_sppu_fast_scraper()
