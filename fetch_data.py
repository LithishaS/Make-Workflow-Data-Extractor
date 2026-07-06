import os
import json
import requests

# ==========================
# Update these values before running
# ==========================

MAKE_API_TOKEN = "YOUR_MAKE_API_TOKEN"
MAKE_SCENARIO_ID = "YOUR_MAKE_SCENARIO_ID"
MAKE_ZONE = "eu1"     # Change if your Make zone is different

OUTPUT_DIR = "output"


class MakeScenarioFetcher:
    def __init__(self, api_token, scenario_id, make_zone="eu1", output_dir="output"):
        self.api_token = api_token.strip()
        self.scenario_id = scenario_id
        self.make_zone = make_zone.strip()
        self.output_dir = output_dir
        self.base_url = f"https://{self.make_zone}.make.com/api/v2"

    def check_values(self):
        if not self.api_token:
            raise ValueError("MAKE_API_TOKEN is missing")
        if not self.scenario_id:
            raise ValueError("MAKE_SCENARIO_ID is missing")
        if not self.make_zone:
            raise ValueError("MAKE_ZONE is missing")

    def make_headers(self):
        return {
            "Authorization": f"Token {self.api_token}",
            "Content-Type": "application/json"
        }

    def get_request(self, endpoint):
        url = f"{self.base_url}{endpoint}"

        response = requests.get(url, headers=self.make_headers(), timeout=30)

        if response.status_code == 401:
            raise Exception("401 Unauthorized: API token is wrong or expired.")
        if response.status_code == 403:
            raise Exception("403 Forbidden: Token does not have required permission.")
        if response.status_code == 404:
            raise Exception("404 Not Found: Scenario ID or endpoint is wrong.")
        if response.status_code == 429:
            raise Exception("429 Rate Limit: Too many API requests.")

        response.raise_for_status()
        return response.json()

    def fetch_scenario_details(self):
        return self.get_request(f"/scenarios/{self.scenario_id}")

    def fetch_scenario_blueprint(self):
        return self.get_request(f"/scenarios/{self.scenario_id}/blueprint")

    def mask_sensitive_data(self, data):
        sensitive_words = [
            "token", "secret", "password", "authorization", "auth",
            "apikey", "api_key", "access_token", "refresh_token",
            "connection", "account", "credential", "hook", "webhook", "key"
        ]

        if isinstance(data, dict):
            masked = {}
            for key, value in data.items():
                key_lower = str(key).lower()

                if any(word in key_lower for word in sensitive_words):
                    masked[key] = "***MASKED***"
                else:
                    masked[key] = self.mask_sensitive_data(value)

            return masked

        if isinstance(data, list):
            return [self.mask_sensitive_data(item) for item in data]

        return data

    def get_blueprint(self, safe_data):
        return (
            safe_data.get("scenario_blueprint", {})
            .get("response", {})
            .get("blueprint", {})
        )

    def get_scenario_details(self, safe_data):
        return safe_data.get("scenario_details", {}).get("scenario", {})

    def extract_nodes(self, blueprint):
        nodes = []

        samples = (
            blueprint.get("metadata", {})
            .get("designer", {})
            .get("samples", {})
        )

        for node in blueprint.get("flow", []):
            node_id = str(node.get("id"))
            mapper = node.get("mapper", {})
            sample_output = samples.get(node_id, {})

            nodes.append({
                "node_id": node.get("id"),
                "node_name": node.get("module"),
                "version": node.get("version"),

                "input_prompt": mapper.get("textPrompt") or mapper.get("prompt"),
                "output_prompt": mapper.get("content"),

                "mapper": self.mask_sensitive_data(mapper),
                "parameters": self.mask_sensitive_data(node.get("parameters", {})),

                "sample_output": self.mask_sensitive_data(sample_output)
            })

        return nodes

    def extract_conversation_history(self, blueprint):
        history = []

        samples = (
            blueprint.get("metadata", {})
            .get("designer", {})
            .get("samples", {})
        )

        if not samples:
            return []

        email_input = samples.get("1", {})
        gemini_output = samples.get("2", {})
        parsed_output = samples.get("4", {})
        notion_output = samples.get("7", {})

        conversation = {
            "input": {
                "from": email_input.get("fromEmail"),
                "subject": email_input.get("subject"),
                "body": email_input.get("fullTextBody")
            },
            "output": {
                "gemini_result": gemini_output.get("result"),
                "parsed_json": parsed_output,
                "notion_result": notion_output.get("result"),
                "email_sent": None
            },
            "time": email_input.get("internalDate")
        }

        # Find sent Gmail output mail automatically from all nodes
        for node in blueprint.get("flow", []):
            node_id = str(node.get("id"))
            module = str(node.get("module", "")).lower()
            mapper = node.get("mapper", {})
            sample_output = samples.get(node_id, {})

            if "gmail" not in module and "email" not in module:
                continue

            output_to = (
                mapper.get("to")
                or mapper.get("email")
                or mapper.get("recipient")
                or sample_output.get("to")
                or sample_output.get("email")
                or sample_output.get("recipient")
            )

            output_subject = (
                mapper.get("subject")
                or sample_output.get("subject")
            )

            output_content = (
                mapper.get("content")
                or mapper.get("body")
                or mapper.get("html")
                or mapper.get("text")
                or sample_output.get("content")
                or sample_output.get("body")
                or sample_output.get("html")
                or sample_output.get("text")
            )

            if output_to or output_content:
                conversation["output"]["email_sent"] = {
                    "node_id": node_id,
                    "node_name": node.get("module"),
                    "to": output_to,
                    "subject": output_subject,
                    "content": output_content,
                    "sample_output": self.mask_sensitive_data(sample_output)
                }

        history.append(conversation)
        return history

    def build_clean_scenario(self, safe_data):
        scenario = self.get_scenario_details(safe_data)
        blueprint = self.get_blueprint(safe_data)

        return {
            "workflow_name": scenario.get("name") or blueprint.get("name"),
            "id": scenario.get("id"),
            "nodes": self.extract_nodes(blueprint),
            "conversation_history": self.extract_conversation_history(blueprint)
        }

    def save_json(self, filename, data):
        os.makedirs(self.output_dir, exist_ok=True)

        file_path = os.path.join(self.output_dir, filename)

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        return file_path

    def run(self):
        self.check_values()

        print("Fetching Make scenario data...")
        print(f"Scenario ID: {self.scenario_id}")
        print(f"Make Zone: {self.make_zone}")
        print("-" * 40)

        scenario_details = self.fetch_scenario_details()
        scenario_blueprint = self.fetch_scenario_blueprint()

        full_data = {
            "scenario_details": scenario_details,
            "scenario_blueprint": scenario_blueprint
        }

        safe_data = self.mask_sensitive_data(full_data)
        clean_data = self.build_clean_scenario(safe_data)

        clean_file = self.save_json("make_scenario.json", clean_data)

        print("Done.")
        print(f"Clean scenario JSON saved at: {clean_file}")


def main():
    fetcher = MakeScenarioFetcher(
        api_token=MAKE_API_TOKEN,
        scenario_id=MAKE_SCENARIO_ID,
        make_zone=MAKE_ZONE,
        output_dir=OUTPUT_DIR
    )

    fetcher.run()


if __name__ == "__main__":
    main()

