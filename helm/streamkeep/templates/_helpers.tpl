{{/*
Expand the name of the chart.
*/}}
{{- define "streamkeep.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Full image reference for a service.
Usage: {{ include "streamkeep.image" (dict "service" .Values.backend "global" .Values.global) }}
*/}}
{{- define "streamkeep.image" -}}
{{ .global.registry }}/{{ .service.image }}:{{ .service.tag }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "streamkeep.labels" -}}
app.kubernetes.io/managed-by: Helm
app.kubernetes.io/part-of: streamkeep
{{- end }}
