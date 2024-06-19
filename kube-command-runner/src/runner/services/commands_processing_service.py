"""
Utils for processing the commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import re
import shlex
from typing import Any, Dict, List, Tuple

import yaml
from tabulate import tabulate

from config import Settings


class CommandProcessingService:
    """Utility class for processing terminal commands."""

    COMMAND_REGISTRY: Dict[str, Tuple[str, List[int]]] = {
        "cost": (r"^kubectl cost\b", [0]),
        "kubectl": (r"^kubectl\b", [0]),
        "helm": (r"^helm\b", [0]),
        "popeye": (r"^popeye\b", [0, 1]),
    }

    # Define allowed and disallowed commands
    # This dictionary combines both the allowed commands and their support for the -o yaml flag.
    ALLOWED_COMMANDS = {
        "get": True,  # Display one or many resources
        "create": True,  # Create a resource from a file or from stdin
        "delete": True,  # Delete resources by file names, stdin, resources and names, or by resources and label selector
        "scale": True,  # Set a new size for a deployment, replica set, or replication controller
        "autoscale": True,  # Auto-scale a deployment, replica set, stateful set, or replication controller
        "events": True,  # List events
        "patch": True,  # Update fields of a resource
        "replace": True,  # Replace a resource by file name or stdin
        "label": True,  # Update the labels on a resource
        "annotate": True,  # Update the annotations on a resource
        "version": True,  # Print the client and server version information
        "describe": False,  # Show details of a specific resource or group of resources
        "explain": False,  # Get documentation for a resource
        "cluster-info": False,  # Display cluster information
        "top": False,  # Display resource (CPU/memory) usage
        "logs": False,  # Print the logs for a container in a pod
        "auth": False,  # Inspect authorization
        "api-resources": False,  # Print the supported API resources on the server
        "api-versions": False,  # Print the supported API versions on the server, in the form of "group/version"
    }

    DISALLOWED_COMMANDS = {
        "kustomize",  # Build a kustomization target from a directory or URL
        "drain",  # Drain node in preparation for maintenance
        "cordon",  # Mark node as unschedulable
        "uncordon",  # Mark node as schedulable
        "certificate",  # Modify certificate resources.
        "taint",  # Update the taints on one or more nodes
        "expose",  # Take a replication controller, service, deployment or pod and expose it as a new Kubernetes service
        "attach",  # Attach to a running container
        "exec",  # Execute a command in a container
        "proxy",  # Run a proxy to the Kubernetes API server
        "port-forward",  # Forward one or more local ports to a pod
        "run",  # Run a particular image on the cluster
        "set",  # Set specific features on objects
        "edit",  # Edit a resource on the server
        "rollout",  # Manage the rollout of a resource
        "cp",  # Copy files and directories to and from containers
        "debug",  # Create debugging sessions for troubleshooting workloads and nodes
        "diff",  # Diff the live version against a would-be applied version
        "apply",  # Apply a configuration to a resource by file name or stdin
        "wait",  # Wait for a specific condition on one or many resources
        "completion",  # Output shell completion code for the specified shell (bash, zsh, fish, or powershell)
        "config",  # Modify kubeconfig files
        "plugin",  # Provides utilities for interacting with plugins
    }

    IGNORED_FIELDS = {
        "spec.finalizers",
        "spec.initContainers",
        "spec.containers",
        "spec.topologySpreadConstraints",
        "spec.affinity",
        "spec.volumes",
        "spec.automountServiceAccountToken",
        "spec.dnsPolicy",
        "spec.enableServiceLinks",
        "spec.securityContext",
        "spec.serviceAccountName",
        "spec.subdomain",
        "spec.terminationGracePeriodSeconds",
        "spec.tolerations",
        "spec.preemptionPolicy",
        "spec.priority",
        "spec.restartPolicy",
        "spec.schedulerName",
        "spec.serviceAccount",
        "spec.audiences",
        "spec.boundObjectRef",
        "status.expirationTimestamp",
        "status.hostIP",
        "metadata.uid",
        "metadata.creationTimestamp",
        "metadata.resourceVersion",
        "metadata.annotations",
        "metadata.labels",
        "metadata.ownerReferences",
        "metadata.generateName",
        "kind",
        "apiVersion",
        "status.conditions",
        "status.containerStatuses",
        "status.initContainerStatuses",
        "status.podIP",
        "status.podIPs",
        "status.startTime",
        "automountServiceAccountToken",
        "creationTimestamp",
        "resourceVersion",
        "clientVersion.compiler",
        "clientVersion.gitCommit",
        "clientVersion.buildDate",
        "clientVersion.gitTreeState",
        "clientVersion.gitVersion",
        "clientVersion.goVersion",
        "serverVersion.gitVersion",
        "serverVersion.goVersion",
        "serverVersion.compiler",
        "serverVersion.gitCommit",
        "serverVersion.gitTreeState",
        "serverVersion.buildDate",
        "kustomizeVersion",
        "spec.podCIDR",
        "spec.podCIDRs",
        "spec.providerID",
        "status.addresses",
        "status.allocatable.ephemeral-storage",
        "status.allocatable.hugepages-1Gi",
        "status.allocatable.hugepages-2Mi",
        "status.capacity.cpu",
        "status.capacity.ephemeral-storage",
        "status.capacity.hugepages-1Gi",
        "status.capacity.hugepages-2Mi",
        "status.capacity.memory",
        "status.capacity.pods",
        "status.daemonEndpoints",
        "status.images",
        "status.volumesInUse",
        "status.volumesAttached",
        "status.nodeInfo.bootID",
        "status.nodeInfo.osImage",
        "status.nodeInfo.systemUUID",
        "status.nodeInfo.machineID",
        "status.nodeInfo.containerRuntimeVersion",
        "status.nodeInfo.kernelVersion",
        "status.nodeInfo.kubeProxyVersion",
        "status.nodeInfo.architecture",
        "status.nodeInfo.kubeletVersion",
        "status.nodeInfo.operatingSystem",
        "metadata.generation",
        "spec.progressDeadlineSeconds",
        "spec.revisionHistoryLimit",
        "spec.selector.matchLabels",
        "spec.strategy",
        "spec.template",
        "spec.template.metadata",
        "spec.template.spec.affinity",
        "spec.template.spec.automountServiceAccountToken",
        "spec.template.spec.containers",
        "spec.template.spec.dnsPolicy",
        "spec.template.spec.restartPolicy",
        "spec.template.spec.schedulerName",
        "spec.template.spec.securityContext",
        "spec.template.spec.serviceAccount",
        "spec.template.spec.serviceAccountName",
        "spec.template.spec.terminationGracePeriodSeconds",
        "spec.template.spec.volumes",
        "status.availableReplicas",
        "status.observedGeneration",
        "status.readyReplicas",
        "status.updatedReplicas",
        "eventTime",
        "firstTimestamp",
        "involvedObject",
        "reportingComponent",
        "reportingInstance",
        "source.component",
        "source.host",
    }

    @classmethod
    def register_command(
        cls, command_name: str, regex_pattern: str, success_codes: List[int]
    ) -> None:
        """
        Register a new command and its validation regex pattern.

        Args:
            command_name (str): The name of the command.
            regex_pattern (str): The regex pattern to validate the command.
        """
        cls.COMMAND_REGISTRY[command_name] = (regex_pattern, success_codes)

    @classmethod
    async def inspect_kubectl_command(cls, command: str) -> Dict[str, bool]:
        """
        Inspects a kubectl command string to check if it is allowed and if it supports -o yaml.

        Args:
            command (str): The kubectl command string to inspect.

        Returns:
            Dict[str, bool: A dictionary with keys 'is_allowed' and 'supports_output_flag' indicating
                    if the command is allowed and if it supports the -o yaml flag.
        """
        result = {"is_allowed": False, "supports_output_flag": False}

        # Use regex to extract the main kubectl command
        match = re.match(r"kubectl\s+([\w-]+)", command)
        if not match:
            return result

        cmd = match.group(1)

        if cmd in cls.DISALLOWED_COMMANDS:
            return result

        if cmd in cls.ALLOWED_COMMANDS:
            result["is_allowed"] = True
            result["supports_output_flag"] = cls.ALLOWED_COMMANDS[cmd]

        return result

    @staticmethod
    async def convert_command_to_list(command: str) -> List[str]:
        """Convert a command string to a command list.

        Args:
            command (str): String command with possible markdown delimiters (```),
                spaces and newlines.

        Returns:
            List[str]: A list where each item is a part of the command to be run.
        """

        # Clean the command string
        command_str = await CommandProcessingService.remove_markdown(command)

        return shlex.split(command_str)

    @classmethod
    async def is_valid_command(cls, command: str) -> bool:
        """Check if a command is valid according to the registered commands.

        Args:
            command (str): The command string to check.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        command = await cls.remove_markdown(command)

        # check if command is allowed
        for command_name, (regex_pattern, _) in cls.COMMAND_REGISTRY.items():
            if re.match(regex_pattern, command):
                command_list = await cls.convert_command_to_list(command)
                if command_list:
                    if command_name == "kubectl" and command_list[0] == "kubectl":
                        allowed: Dict[str, bool] = await cls.inspect_kubectl_command(command)
                        return allowed["is_allowed"]
                    elif command_name == "cost" and command_list[:2] == ["kubectl", "cost"]:
                        return True
                    elif command_list[0] == command_name:
                        return True
        return False

    @staticmethod
    async def remove_markdown(command_string: str) -> str:
        """Clean the command string.
        Remove leading/trailing markdown delimiters (```), spaces and newlines.

        Args:
            command_string (str): The command string to clean.

        Returns:
            str: Cleaned command string.
        """
        return command_string.strip("` \n").strip()

    @classmethod
    async def process_kubectl_command(cls, command: str) -> str:
        """
        Processes the kubectl command by adding necessary flags based on the command type.

        Args:
            command (str): The kubectl command string to check and modify if necessary.

        Returns:
            str: The modified command string with additional flags added if applicable.
        """
        # Check if the command is allowed and if it supports the '-o yaml' flag
        result = await cls.inspect_kubectl_command(command)
        if result["is_allowed"] and result["supports_output_flag"]:
            # Split the command into parts to check for existing output flags
            parts = shlex.split(command)
            if "-o" not in parts and not any(part.startswith("--output=") for part in parts):
                command += " -o yaml"

        # Apply specific modifications for certain commands
        if command.startswith("kubectl logs"):
            if "--tail" not in command:
                command += " --tail 50"

        return command

    @classmethod
    async def process_kubectl_cost_command(cls, command: str, settings: Settings) -> str:
        """
        Processes the kubectl cost command by adding necessary flags.

        Args:
            command (str): The kubectl cost command string to check and modify if necessary.

        Returns:
            str: The modified command string with additional flags added.
        """
        # Fetch values from the settings
        service_port = settings.service_port
        service_name = settings.service_name
        kubecost_namespace = settings.kubecost_namespace

        # Check if the command starts with 'kubectl cost'
        if command.startswith("kubectl cost"):
            # Add the specified flags if they are not already present
            required_flags = [
                f"--service-port {service_port}",
                f"--service-name {service_name}",
                f"--kubecost-namespace {kubecost_namespace}",
                "--allocation-path /allocation/compute",
            ]
            for flag in required_flags:
                if flag not in command:
                    command += f" {flag}"

        return command

    @classmethod
    async def flatten_dict(
        cls, d: Dict[str, Any], parent_key: str = "", sep: str = "."
    ) -> Dict[str, Any]:
        """
        Flattens a nested dictionary.

        Args:
            d (Dict[str, Any]): The dictionary to flatten.
            parent_key (str): The base key string for the current level of recursion.
            sep (str): The separator between parent and child keys.

        Returns:
            Dict[str, Any]: The flattened dictionary.
        """
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if cls.is_ignored(new_key):
                continue
            if isinstance(v, dict):
                fd = await cls.flatten_dict(v, new_key, sep=sep)
                items.extend(fd.items())
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    if isinstance(item, dict):
                        fd = await cls.flatten_dict(item, f"{new_key}{sep}{i}", sep=sep)
                        items.extend(fd.items())
                    else:
                        items.append((f"{new_key}{sep}{i}", item))
            else:
                items.append((new_key, v))
        return dict(items)

    @classmethod
    def is_ignored(cls, field: str) -> bool:
        """
        Check if a field should be ignored based on the IGNORED_FIELDS patterns.

        Args:
            field (str): The field to check.

        Returns:
            bool: True if the field matches any ignore pattern, False otherwise.
        """
        for pattern in cls.IGNORED_FIELDS:
            if field == pattern or field.startswith(f"{pattern}."):
                return True
        return False

    @classmethod
    async def yaml_to_markdown(cls, yaml_str: str) -> str:
        """
        Converts a YAML string to a Markdown table, handling nested properties.

        Args:
            yaml_str (str): The YAML string to convert.

        Returns:
            str: The Markdown table representation of the YAML string.
        """
        if not yaml_str.strip():
            return ""

        data = yaml.safe_load(yaml_str)
        if isinstance(data, dict) and "items" in data:
            data = data["items"]

        if not isinstance(data, list):
            data = [data]

        headers = set()
        rows = []

        for item in data:
            flat_item = await cls.flatten_dict(item)
            headers.update(flat_item.keys())
            rows.append(flat_item)

        headers = sorted(headers)
        table_data = [[row.get(header, "") for header in headers] for row in rows]
        markdown_table = tabulate(table_data, headers, tablefmt="pipe")
        return markdown_table

    @classmethod
    async def to_markdown(cls, output: str) -> str:
        """
        Converts output to a Markdown code block.

        Args:
            output (str): The output of `kubectl describe` command.

        Returns:
            str: The Markdown representation of the describe output wrapped in a code block.
        """
        return f"```\n{output.strip()}\n```"

    @classmethod
    async def process_bash(cls, output: str) -> str:
        """
        Process the output of a bash command to remove ANSI escape sequences.

        Args:
            output (str): The string output from a bash command that
                may contain ANSI escape sequences.

        Returns:
            str: The processed string with ANSI escape sequences removed.
        """
        # Regex to match ANSI escape sequences
        ansi_escape = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")

        # Remove ANSI escape sequences from the string
        return ansi_escape.sub("", output)

    @classmethod
    async def process_single_markdown_result(cls, output: str) -> str:
        """
        Process a markdown table with a single row into a row-based format.

        Args:
            output (str): The string containing a markdown table with a single row.

        Returns:
            str: The processed string in a row-based format,
                with each header-value pair on a new line.
        """
        # Split the markdown table into lines
        lines = output.strip().split("\n")

        if len(lines) - 2 > 1:  # Subtracting header and delimiter lines
            return output

        if lines[0] == "":
            return output

        # Extract headers and values
        headers = [header.strip() for header in re.split(r"\s*\|\s*", lines[0])[1:-1]]
        values = [value.strip() for value in re.split(r"\s*\|\s*", lines[2])[1:-1]]

        # Format the row-based output
        result = "\n".join(f"{header}: {value}" for header, value in zip(headers, values))

        return await cls.to_markdown(result)
