from build_xml import df, build_response

for severity in ["Critical", "Major", "Minor", "Warning", "Cleared"]:
    rows = df[df["Severity"] == severity]     # keep only matching rows
    with open(f"response_{severity}.xml", "w") as f:
        f.write(build_response(rows))
    print(severity, len(rows))