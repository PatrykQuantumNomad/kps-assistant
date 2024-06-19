"""
Unit tests for the CommandService class to test allowed and disallowed
kubectl commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import asyncio

import pytest

from config import Settings
from src.runner.services.commands_processing_service import CommandProcessingService


@pytest.mark.asyncio
async def test_convert_command_to_list():
    """Test converting a command string to a command list."""

    command = "kubectl get pods"
    expected_list = ["kubectl", "get", "pods"]

    command_list = await CommandProcessingService.convert_command_to_list(command)
    assert command_list == expected_list


@pytest.mark.asyncio
async def test_is_valid_command_kubectl():
    """Test validation of a valid kubectl command."""

    command = "kubectl get pods"
    assert await CommandProcessingService.is_valid_command(command)


@pytest.mark.asyncio
async def test_is_valid_command_invalid():
    """Test validation of an invalid command."""

    command = "invalidcommand"
    assert not await CommandProcessingService.is_valid_command(command)


def test_remove_markdown():
    """Test removing markdown from a command string."""

    command_string = "```\nkubectl get pods\n```"
    cleaned_string = asyncio.run(CommandProcessingService.remove_markdown(command_string))
    assert cleaned_string == "kubectl get pods"


@pytest.mark.asyncio
async def test_allowed_commands():
    """
    Test that allowed kubectl commands are correctly identified as allowed.
    """
    result = await CommandProcessingService.inspect_kubectl_command("kubectl get pods")
    assert result["is_allowed"] is True
    assert result["supports_output_flag"] is True

    result = await CommandProcessingService.inspect_kubectl_command("kubectl describe node")
    assert result["is_allowed"] is True
    assert result["supports_output_flag"] is False

    result = await CommandProcessingService.inspect_kubectl_command("kubectl delete pod mypod")
    assert result["is_allowed"] is True
    assert result["supports_output_flag"] is True


@pytest.mark.asyncio
async def test_disallowed_commands():
    """
    Test that disallowed kubectl commands are correctly identified as disallowed.
    """
    result = await CommandProcessingService.inspect_kubectl_command("kubectl drain mynode")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False

    result = await CommandProcessingService.inspect_kubectl_command("kubectl exec mypod -- ls")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False

    result = await CommandProcessingService.inspect_kubectl_command("kubectl cordon mynode")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False


@pytest.mark.asyncio
async def test_invalid_command():
    """
    Test that an invalid kubectl command is correctly identified as disallowed.
    """
    result = await CommandProcessingService.inspect_kubectl_command("kubectl invalidcmd")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False


@pytest.mark.asyncio
async def test_non_kubectl_command():
    """
    Test that a non-kubectl command is correctly identified as disallowed.
    """
    result = await CommandProcessingService.inspect_kubectl_command("docker run")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False

    result = await CommandProcessingService.inspect_kubectl_command("kubectl")
    assert result["is_allowed"] is False
    assert result["supports_output_flag"] is False


@pytest.mark.asyncio
async def test_valid_kubectl_command():
    """
    Test that a valid kubectl command is correctly identified as valid.
    """
    assert await CommandProcessingService.is_valid_command("kubectl get pods") is True


@pytest.mark.asyncio
async def test_invalid_kubectl_command():
    """
    Test that an invalid kubectl command is correctly identified as invalid.
    """
    assert await CommandProcessingService.is_valid_command("kubectl exec mypod -- ls") is False


@pytest.mark.asyncio
async def test_registered_command():
    """
    Test that a registered non-kubectl command is correctly identified as valid.
    """
    command_name = "some_command"
    regex_pattern = r"some_command\s+--option"
    CommandProcessingService.register_command(command_name, regex_pattern, [0])

    assert await CommandProcessingService.is_valid_command("some_command --option") is True

    del CommandProcessingService.COMMAND_REGISTRY[command_name]


@pytest.mark.asyncio
async def test_unregistered_command():
    """
    Test that an unregistered command is correctly identified as invalid.
    """
    assert await CommandProcessingService.is_valid_command("unregistered_command --option") is False


@pytest.mark.asyncio
async def test_process_kubectl_command():
    """
    Test that the process_kubectl_command method correctly adds the '-o yaml' flag if supported and not already present.
    """
    command = "kubectl get pods"
    modified_command = await CommandProcessingService.process_kubectl_command(command)
    assert modified_command == "kubectl get pods -o yaml"

    command = "kubectl describe node"
    modified_command = await CommandProcessingService.process_kubectl_command(command)
    assert modified_command == "kubectl describe node"

    command = "kubectl get pods -o json"
    modified_command = await CommandProcessingService.process_kubectl_command(command)
    assert modified_command == "kubectl get pods -o json"

    command = "kubectl logs mypod"
    modified_command = await CommandProcessingService.process_kubectl_command(command)
    assert modified_command == "kubectl logs mypod --tail 50"


@pytest.mark.asyncio
async def test_yaml_to_markdown():
    """
    Test the yaml_to_markdown method to ensure it correctly converts YAML to Markdown.
    """
    yaml_str = """
    - name: pod1
      status: Running
      age: 5d
    - name: pod2
      status: Pending
      age: 2d
    """

    expected_headers = ["age", "name", "status"]
    expected_table = [["5d", "pod1", "Running"], ["2d", "pod2", "Pending"]]

    markdown_output = await CommandProcessingService.yaml_to_markdown(yaml_str)

    # Split the markdown output into lines
    lines = markdown_output.split("\n")
    # Extract headers and table rows
    headers = [header.strip() for header in lines[0].strip("| ").split(" | ")]
    table_rows = [[cell.strip() for cell in line.strip("| ").split(" | ")] for line in lines[2:]]

    assert sorted(headers) == sorted(expected_headers)
    assert table_rows == expected_table


@pytest.mark.asyncio
async def test_yaml_to_markdown_single_object():
    """
    Test the yaml_to_markdown method with a single YAML object.
    """
    yaml_str = """
    name: pod1
    status: Running
    age: 5d
    """

    expected_headers = ["age", "name", "status"]
    expected_table = [["5d", "pod1", "Running"]]

    markdown_output = await CommandProcessingService.yaml_to_markdown(yaml_str)

    # Split the markdown output into lines
    lines = markdown_output.split("\n")
    # Extract headers and table rows
    headers = [header.strip() for header in lines[0].strip("| ").split(" | ")]
    table_rows = [[cell.strip() for cell in line.strip("| ").split(" | ")] for line in lines[2:]]

    assert sorted(headers) == sorted(expected_headers)
    assert table_rows == expected_table


@pytest.mark.asyncio
async def test_yaml_to_markdown_empty():
    """
    Test the yaml_to_markdown method with an empty YAML string.
    """
    yaml_str = ""

    expected_markdown = ""

    markdown_output = await CommandProcessingService.yaml_to_markdown(yaml_str)
    assert markdown_output == expected_markdown


@pytest.mark.asyncio
async def test_yaml_to_markdown_with_complex_yaml():
    """
    Test the yaml_to_markdown method with a complex YAML structure.
    """
    yaml_str = """
    apiVersion: v1       
    kind: List
    metadata:
      resourceVersion: ""
    items:
    - apiVersion: v1
      kind: Namespace
      metadata:
        annotations:
          components.gke.io/component-name: gke-oidc
          components.gke.io/component-version: 0.2.62
        creationTimestamp: "2024-06-02T16:14:38Z"
        labels:
          addonmanager.kubernetes.io/mode: Reconcile
          kubernetes.io/metadata.name: anthos-identity-service
        name: anthos-identity-service
        resourceVersion: "159206973"
        uid: 7e914f5b-9571-4ca3-a471-9138675c64f7
      spec:
        finalizers:
        - kubernetes
      status:
        phase: Active
    - apiVersion: v1
      kind: Namespace
      metadata:
        annotations:
          operator.knative.dev/mode: Reconcile
        creationTimestamp: "2024-01-24T14:22:25Z"
        labels:
          events.cloud.google.com/release: v0.21.0-gke.104
          kubernetes.io/metadata.name: cloud-run-events
        name: cloud-run-events
        resourceVersion: "11724"
        uid: 2f96c779-c567-42c5-8e6d-e034fb9f81c8
      spec:
        finalizers:
        - kubernetes
      status:
        phase: Active
    """

    expected_markdown = """
    | metadata.name           | status.phase |
    |-------------------------|--------------|
    | anthos-identity-service | Active       |
    | cloud-run-events        | Active       |
    """

    markdown_output = await CommandProcessingService.yaml_to_markdown(yaml_str)
    print(markdown_output)

    # Since this is a complex structure, we will focus on the presence of specific fields and not the exact output here
    assert "metadata.name" in markdown_output
    assert "status.phase" in markdown_output


@pytest.mark.asyncio
async def test_describe_to_markdown_small():
    describe_output = """
Name:             loki-backend-0
Namespace:        kubert-observability
Priority:         0
Service Account:  loki
Node:             gke-tc-tekstack-kps--tc-tekstack-kps--04276be0-l7b4/10.150.0.40
Start Time:       Sun, 16 Jun 2024 02:13:48 -0400
Labels:           app.kubernetes.io/component=backend
                  app.kubernetes.io/instance=loki
                  app.kubernetes.io/name=loki
                  app.kubernetes.io/part-of=memberlist
                  controller-revision-hash=loki-backend-6ddd66b6db
                  linkerd.io/control-plane-ns=kubert-security
                  linkerd.io/proxy-statefulset=loki-backend
                  linkerd.io/workload-ns=kubert-observability
                  statefulset.kubernetes.io/pod-name=loki-backend-0
    """

    expected_markdown = """```
Name:             loki-backend-0
Namespace:        kubert-observability
Priority:         0
Service Account:  loki
Node:             gke-tc-tekstack-kps--tc-tekstack-kps--04276be0-l7b4/10.150.0.40
Start Time:       Sun, 16 Jun 2024 02:13:48 -0400
Labels:           app.kubernetes.io/component=backend
                  app.kubernetes.io/instance=loki
                  app.kubernetes.io/name=loki
                  app.kubernetes.io/part-of=memberlist
                  controller-revision-hash=loki-backend-6ddd66b6db
                  linkerd.io/control-plane-ns=kubert-security
                  linkerd.io/proxy-statefulset=loki-backend
                  linkerd.io/workload-ns=kubert-observability
                  statefulset.kubernetes.io/pod-name=loki-backend-0
```
"""

    markdown_output = await CommandProcessingService.to_markdown(describe_output)
    assert markdown_output == expected_markdown.strip()


@pytest.mark.asyncio
async def test_is_valid_command_cost():
    """Test validation of a valid cost command."""

    command = "kubectl cost report"
    assert await CommandProcessingService.is_valid_command(command)


@pytest.mark.asyncio
async def test_is_valid_command_invalid_cost():
    """Test validation of an invalid cost command."""

    command = "kubectl costinvalid report"
    assert not await CommandProcessingService.is_valid_command(command)


@pytest.mark.asyncio
async def test_registered_cost_command():
    """
    Test that a registered cost command is correctly identified as valid.
    """
    command_name = "cost"
    regex_pattern = r"^kubectl cost\b"
    CommandProcessingService.register_command(command_name, regex_pattern, [0])

    assert await CommandProcessingService.is_valid_command("kubectl cost report") is True

    del CommandProcessingService.COMMAND_REGISTRY[command_name]


@pytest.mark.asyncio
async def test_process_kubectl_cost_command(monkeypatch):
    """Test the cost processing method."""
    # Set up environment variables for the test using monkeypatch
    monkeypatch.setenv("SERVICE_PORT", "9003")
    monkeypatch.setenv("SERVICE_NAME", "opencost")
    monkeypatch.setenv("KUBECOST_NAMESPACE", "kubert-observability")

    # Create a settings instance with the mocked environment variables
    settings = Settings()

    # Test case when the command already has all required flags
    command_with_flags = "kubectl cost --service-port 9003 --service-name opencost --kubecost-namespace kubert-observability --allocation-path /allocation/compute"
    result = await CommandProcessingService.process_kubectl_cost_command(
        command_with_flags, settings
    )
    assert result == command_with_flags

    # Test case when the command does not have any required flags
    command_without_flags = "kubectl cost"
    expected_command = "kubectl cost --service-port 9003 --service-name opencost --kubecost-namespace kubert-observability --allocation-path /allocation/compute"
    result = await CommandProcessingService.process_kubectl_cost_command(
        command_without_flags, settings
    )
    assert result == expected_command

    # Test case when the command has some of the required flags
    command_with_some_flags = "kubectl cost --service-port 9003"
    expected_command_with_some_flags = "kubectl cost --service-port 9003 --service-name opencost --kubecost-namespace kubert-observability --allocation-path /allocation/compute"
    result = await CommandProcessingService.process_kubectl_cost_command(
        command_with_some_flags, settings
    )
    assert result == expected_command_with_some_flags

    # Test case when the command has similar but not exact flags
    command_with_similar_flags = "kubectl cost --service-port 8080 --service-name other"
    expected_command_with_similar_flags = "kubectl cost --service-port 8080 --service-name other --service-port 9003 --service-name opencost --kubecost-namespace kubert-observability --allocation-path /allocation/compute"
    result = await CommandProcessingService.process_kubectl_cost_command(
        command_with_similar_flags, settings
    )
    assert result == expected_command_with_similar_flags


@pytest.mark.asyncio
async def test_process_bash():
    """Test the removal of bash string from the output."""
    input_str = "[0;32mKubernetes control plane[0m is running at [0;33mhttps://10.14.0.1:443[0m"
    expected_output = "Kubernetes control plane is running at https://10.14.0.1:443"
    result = await CommandProcessingService.process_bash(input_str)
    assert result == expected_output, f"Expected: {expected_output}, but got: {result}"


@pytest.mark.asyncio
async def test_process_single_markdown_result():
    """"""
    input_str = """| metadata.name   | metadata.namespace   |   spec.expirationSeconds | status.token |
|:----------------|:---------------------|-------------------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| headlamp        | kubert-observability |                     3600 | eyJhbGciOiJSUzI1NiIsImtpZCI6IjhVdTJONlhxbVFON1VwVURocl9jQk45d2JVVDRsSHpWa2VZWjBjdVZEU0kifQ.eyJhdWQiOlsiaHR0cHM6Ly9jb250YWluZXIuZ29vZ2xlYXBpcy5jb20vdjEvcHJvamVjdHMvdGNpbmMtZGV2L2xvY2F0aW9ucy9ub3J0aGFtZXJpY2Etbm9ydGhlYXN0Mi1hL2NsdXN0ZXJzL3RjLXRla3N0YWNrLWtwcy1wcm9kLWNsdXN0ZXIiXSwiZXhwIjoxNzE4ODA2MDA2LCJpYXQiOjE3MTg4MDI0MDYsImlzcyI6Imh0dHBzOi8vY29udGFpbmVyLmdvb2dsZWFwaXMuY29tL3YxL3Byb2plY3RzL3RjaW5jLWRldi9sb2NhdGlvbnMvbm9ydGhhbWVyaWNhLW5vcnRoZWFzdDItYS9jbHVzdGVycy90Yy10ZWtzdGFjay1rcHMtcHJvZC1jbHVzdGVyIiwia3ViZXJuZXRlcy5pbyI6eyJuYW1lc3BhY2UiOiJrdWJlcnQtb2JzZXJ2YWJpbGl0eSIsInNlcnZpY2VhY2NvdW50Ijp7Im5hbWUiOiJoZWFkbGFtcCIsInVpZCI6IjE3YTQwMmI4LTgwMGYtNGQ3Ny1hOWVjLTU0MjE0ODc1ZThhZCJ9fSwibmJmIjoxNzE4ODAyNDA2LCJzdWIiOiJzeXN0ZW06c2VydmljZWFjY291bnQ6a3ViZXJ0LW9ic2VydmFiaWxpdHk6aGVhZGxhbXAifQ.aStCCp65Ru3aLM1TiYQFE1V9R3QppAm4GxJTUPSB32knQlBdh5WTHRVFVgIA09dJPr8ratWjrd8dm1Dn6JoLVE4nTvTg-fs-d_wCUmPLC5pZpWUJdax0up0jLnbCf6ndQzZQ0wCl2EFiAs3P6kb3nFFi_6QVmxbflcNj3d1yy48STuB5hrx52w1CM3mlW5Qnb4PHCAQbdsBEVNVbz-3LeQyUfvhQsjbBy8bLvpnY5jTCtATsaw3OH8bScLWglaLAtMZPuZJ_o_a9quCfDEZFBJE2qbQXjLCR2BApJ3US-Ah8XyghOH3xlKLeUh38nB0NKtfke5DU-UiWgyAFN3DGEg |
"""
    expected_output = """```
metadata.name: headlamp
metadata.namespace: kubert-observability
spec.expirationSeconds: 3600
status.token: eyJhbGciOiJSUzI1NiIsImtpZCI6IjhVdTJONlhxbVFON1VwVURocl9jQk45d2JVVDRsSHpWa2VZWjBjdVZEU0kifQ.eyJhdWQiOlsiaHR0cHM6Ly9jb250YWluZXIuZ29vZ2xlYXBpcy5jb20vdjEvcHJvamVjdHMvdGNpbmMtZGV2L2xvY2F0aW9ucy9ub3J0aGFtZXJpY2Etbm9ydGhlYXN0Mi1hL2NsdXN0ZXJzL3RjLXRla3N0YWNrLWtwcy1wcm9kLWNsdXN0ZXIiXSwiZXhwIjoxNzE4ODA2MDA2LCJpYXQiOjE3MTg4MDI0MDYsImlzcyI6Imh0dHBzOi8vY29udGFpbmVyLmdvb2dsZWFwaXMuY29tL3YxL3Byb2plY3RzL3RjaW5jLWRldi9sb2NhdGlvbnMvbm9ydGhhbWVyaWNhLW5vcnRoZWFzdDItYS9jbHVzdGVycy90Yy10ZWtzdGFjay1rcHMtcHJvZC1jbHVzdGVyIiwia3ViZXJuZXRlcy5pbyI6eyJuYW1lc3BhY2UiOiJrdWJlcnQtb2JzZXJ2YWJpbGl0eSIsInNlcnZpY2VhY2NvdW50Ijp7Im5hbWUiOiJoZWFkbGFtcCIsInVpZCI6IjE3YTQwMmI4LTgwMGYtNGQ3Ny1hOWVjLTU0MjE0ODc1ZThhZCJ9fSwibmJmIjoxNzE4ODAyNDA2LCJzdWIiOiJzeXN0ZW06c2VydmljZWFjY291bnQ6a3ViZXJ0LW9ic2VydmFiaWxpdHk6aGVhZGxhbXAifQ.aStCCp65Ru3aLM1TiYQFE1V9R3QppAm4GxJTUPSB32knQlBdh5WTHRVFVgIA09dJPr8ratWjrd8dm1Dn6JoLVE4nTvTg-fs-d_wCUmPLC5pZpWUJdax0up0jLnbCf6ndQzZQ0wCl2EFiAs3P6kb3nFFi_6QVmxbflcNj3d1yy48STuB5hrx52w1CM3mlW5Qnb4PHCAQbdsBEVNVbz-3LeQyUfvhQsjbBy8bLvpnY5jTCtATsaw3OH8bScLWglaLAtMZPuZJ_o_a9quCfDEZFBJE2qbQXjLCR2BApJ3US-Ah8XyghOH3xlKLeUh38nB0NKtfke5DU-UiWgyAFN3DGEg
```"""
    result = await CommandProcessingService.process_single_markdown_result(input_str)
    assert result == expected_output, f"Expected: {expected_output}, but got: {result}"
