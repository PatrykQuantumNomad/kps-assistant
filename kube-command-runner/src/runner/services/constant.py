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
    "type",
}