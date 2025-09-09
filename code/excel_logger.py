def log_background_results_to_excel(background_results, week_number, wb):
    if "League_Results" not in wb.sheetnames:
        sheet = wb.create_sheet("League_Results")
        sheet.append(["Week", "Team 1", "Score 1", "Team 2", "Score 2", "Winner"])
    else:
        sheet = wb["League_Results"]

    for result in background_results:
        sheet.append([week_number] + list(result))
