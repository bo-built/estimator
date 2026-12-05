from django.db import IntegrityError
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework import status

from estimator.api_utils import AuthenticatedApiView
from estimator.models import Project
from estimator import serializers

from estimator import services


class ProjectApi(AuthenticatedApiView):
    def get(self, request, project_pk=None):
        if project_pk:
            project = get_object_or_404(
                Project,
                user=request.user,
                pk=project_pk
            )
            serializer = serializers.ProjectDetailSerializer(project)
        else:
            projects = request.user.project_set.all()
            serializer = serializers.ProjectSerializer(projects, many=True)
        return Response(
            serializer.data
        )

    def post(self, request):
        serializer = serializers.ProjectInfoSerializer(
            data=request.data,
            context={'user': request.user}
        )
        if not serializer.is_valid():
            return Response(
                {
                    'status': 'error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        project_name = serializer.validated_data.get('project_name')
        description = serializer.validated_data.get('description')

        try:
            project = services.create_project(
                user=request.user,
                project_name=project_name,
                description=description
            )
            serializer = serializers.ProjectSerializer(project)
            return Response(
                {
                    'status': 'Ok',
                    'project': serializer.data,
                }
            )
        except IntegrityError:
            return Response(
                {
                    'status': 'error',
                    'message': 'project_name must be unique',
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as exc:  # noqa TO DO
            return Response(
                {
                    'status': 'error',
                    'message': 'POST error',
                },
                status=status.HTTP_418_IM_A_TEAPOT
            )

    def patch(self, request, project_pk=None):
        project = get_object_or_404(
            Project,
            user=request.user,
            pk=project_pk
        )
        serializer = serializers.ProjectInfoSerializer(
            data=request.data,
            context={'user': request.user, 'project': project},
            partial=True
        )
        if not serializer.is_valid():
            return Response(
                {
                    'status': 'error',
                    'message': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        project_name = serializer.validated_data.get('project_name')
        description = serializer.validated_data.get('description')

        try:
            project = services.update_project(
                project=project,
                project_name=project_name,
                description=description
            )
            serializer = serializers.ProjectSerializer(project)
            return Response(
                {
                    'status': 'Ok',
                    'project': serializer.data,
                }
            )
        except IntegrityError:
            return Response(
                {
                    'status': 'error',
                    'message': 'project_name must be unique',
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class DeleteProjectApi(AuthenticatedApiView):
    def delete(self, request, project_pk=None):
        project = get_object_or_404(
            request.user.project_set,
            pk=project_pk
        )
        project.delete()
        return Response(
            {
                'status': 'Ok',
                'deleted_project_pk': project_pk,
            }
        )
